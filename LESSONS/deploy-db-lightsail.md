# Деплой PostgreSQL (и backend) на AWS Lightsail

> Инструкция для учеников: как развернуть базу данных своего проекта на своём сервере,
> как это сделано у Unisphere. Все команды проверены на Ubuntu 22.04 + PostgreSQL 16.

## 0. Зачем это нужно

- Локальная БД живёт на твоём ноутбуке: если он выключен или ушёл из сети — у всех падает БД.
- Облачный сервер доступен 24/7, к нему можно подключаться откуда угодно.
- Это то же самое, что мы делаем с Unisphere: код приложения не меняем, меняем только `DATABASE_URL`.

## 1. Что понадобится

- Аккаунт AWS (нужна карта для верификации).
- SSH-клиент (на Windows 10/11 идёт встроенный `ssh`/`scp`).
- Название твоего проекта и твоей БД.

## 2. Создание инстанса Lightsail

1. Зайди в консоль **AWS Lightsail** → **Create instance**.
2. Регион — ближайший к тебе (например `eu-west-2`).
3. Образ: **Linux/Unix → Ubuntu 22.04 LTS**.
4. План: для учёбы хватит самого дешёвого (`$3.50` — 512 MB RAM, `$5` — 1 GB).
5. Назови инстанс, создай.
6. Дождись статуса **Running**. Внизу страницы инстанса будет блок
   **Connect → SSH keys → Download default key** — скачай ключ (например `LightsailDefaultKey.pem`).
7. Запиши **Public IP address** — это адрес, по которому ты будешь подключаться.

> Ключ `.pem` — это твой приватный пароль от сервера. **Не коммить его в git**
> (добавь `*.pem` в `.gitignore`) и никому не отдавай.

## 3. Подключение по SSH

На Windows (PowerShell), с ключом `LightsailDefaultKey.pem`:

```powershell
ssh -i C:\путь\LightsailDefaultKey.pem ubuntu@<server_ip>
```

При первом входе напиши `yes` на вопрос про fingerprint. Попал в консоль сервера.

## 4. Установка PostgreSQL 16

Ubuntu 22.04 ставит PostgreSQL 14 из коробки, а нам нужна 16 — ставим из
официального репозитория PGDG:

```bash
sudo apt-get update
sudo apt-get install -y postgresql-common
sudo /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y
sudo apt-get install -y postgresql-16
sudo systemctl enable --now postgresql
```

Проверка:

```bash
pg_lsclusters
# 16  main  5432  online  ...
```

## 5. Создание пользователя и базы

Подставляй свои значения вместо `<user>`, `<password>`, `<db_name>`:

```bash
sudo -u postgres psql -c "CREATE USER <user> WITH PASSWORD '<password>';"
sudo -u postgres psql -c "CREATE DATABASE <db_name> OWNER <user>;"
```

Проверка:

```bash
sudo -u postgres psql -c '\du'   # список пользователей
sudo -u postgres psql -c '\l'    # список баз
```

## 6. Разрешить подключение по сети

По умолчанию Postgres слушает только `localhost` (только сам сервер). Чтобы
твой бэкенд с ноутбука достучался до серверной БД, нужно два шага.

### Шаг 1 — `postgresql.conf`

```bash
sudo sed -i "s/^#listen_addresses = .*/listen_addresses = '*'/" /etc/postgresql/16/main/postgresql.conf
```

### Шаг 2 — `pg_hba.conf` (кто и откуда может входить)

```bash
echo "host all all 0.0.0.0/0 scram-sha-256" | sudo tee -a /etc/postgresql/16/main/pg_hba.conf
```

Перезапусти:

```bash
sudo systemctl restart postgresql
```

### Шаг 3 — фаервол AWS Lightsail

В консоли Lightsail → твой инстанс → вкладка **Networking → IPv4 firewall**.
Добавь правило:

| Тип | Протокол | Порт | Source |
|---|---|---|---|
| Custom | TCP | 5432 | 0.0.0.0/0 (или твоя сеть) |

> Без этого шага порт 5432 снаружи закрыт, сколько бы Postgres ни слушал.

## 7. Подключение из проекта

В `.env` своего backend замени `DATABASE_URL`:

```
# SQLAlchemy async + asyncpg (как в Unisphere)
DATABASE_URL=postgresql+asyncpg://<user>:<password>@<server_ip>:5432/<db_name>
```

Если проект синхронный (psycopg2):

```
DATABASE_URL=postgresql+psycopg2://<user>:<password>@<server_ip>:5432/<db_name>
```

Проверка связи с ноутбука:

```powershell
Test-NetConnection <server_ip> -Port 5432   # TcpTestSucceeded : True
```

## 8. Миграции

Если проект на Alembic — прогнать миграции один раз (лучше с сервера, где стоит БД,
или со своей машины, указав серверный `DATABASE_URL`):

```bash
alembic upgrade head
```

## 9. (Опционально) развернуть backend на сервере

Чтобы не зависеть от ноутбука вообще, подними backend прямо на сервере.

```bash
# на сервере
mkdir -p ~/unisphere/backend
# с ноутбука скопировать исходники (без .venv/.env/__pycache__):
scp -i C:\путь\LightsailDefaultKey.pem -r app alembic alembic.ini requirements.txt ubuntu@<server_ip>:unisphere/backend/

# на сервере
cd ~/unisphere/backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cat > .env <<'ENV'
DATABASE_URL=postgresql+asyncpg://<user>:<password>@localhost:5432/<db_name>
SECRET_KEY=<random_secret>
ENV
.venv/bin/alembic upgrade head
```

Сервис через `systemd` (`/etc/systemd/system/unisphere.service`):

```ini
[Unit]
Description=Unisphere backend
After=network.target postgresql.service

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/unisphere/backend
Environment=PATH=/home/ubuntu/unisphere/backend/.venv/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=/home/ubuntu/unisphere/backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now unisphere
sudo systemctl status unisphere
curl http://localhost:8000/
```

> В фаерволе Lightsail открой ещё порт `8000` (TCP), чтобы Swagger был доступен снаружи:
> `http://<server_ip>:8000/docs`.
>
> **Важно:** `--workers 1` — если у проекта WebSocket-чаты с in-memory-менеджером
> (как в Unisphere), несколько воркеров разорвут соединения.

## 10. Проверка

- С ноутбука: `Test-NetConnection <server_ip> -Port 5432` → `True`.
- `psql -h <server_ip> -U <user> -d <db_name>` → можно вводить SQL.
- Swagger: `http://<server_ip>:8000/docs` → логин под тестовым пользователем.

## 11. Частые ошибки

| Ошибка | Причина и решение |
|---|---|
| `Connection refused` / `TcpTestSucceeded: False` | Фаервол Lightsail не открыл порт, или Postgres не перезапущен. См. шаги 6.2–6.3. |
| `no pg_hba.conf entry for host ...` | Не добавили правило в `pg_hba.conf` (шаг 6.2) или забыли перезапустить службу. |
| `password authentication failed` | Пароль в `DATABASE_URL` не совпадает с тем, что задали в `CREATE USER` (шаг 5). |
| `role "<user>" does not exist` | Пользователь не создан — повтори шаг 5. |
| `UnicodeDecodeError` с кириллицей | На твоём Windows-ноутбуке уже слушает локальный PostgreSQL на том же порте — подключение ушло не на сервер, а на локальную БД. Проверь `Test-NetConnection` и номер порта. |
| Windows: `Permissions for 'key.pem' are too open` | Ограничь права на ключ: `icacls key.pem /inheritance:r /grant:r "$env:USERNAME:R"`. |
| `ssh` долго висит, потом таймаут | Фаервол Lightsail не пускает SSH (порт 22), либо неверный IP/ключ. |

## Безопасность (обязательно к прочтению)

- Открытый на весь интернет порт `5432` — это мишень для ботов-сканеров: они
  перебирают пароли 24/7. Ставь **длинный случайный пароль**, а не `password123`.
- Безопаснее держать БД на `localhost` и ходить через **SSH-туннель**:

  ```powershell
  ssh -i C:\путь\key.pem -L 5433:localhost:5432 ubuntu@<server_ip> -N
  ```

  тогда в `DATABASE_URL` указываешь `localhost:5433`, а порт 5432 наружу не открываешь вовсе.
- Никогда не коммить `.env` и `.pem`-ключи в git.
