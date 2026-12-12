import { Button } from "@/components/ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { AspectRatio } from "@radix-ui/react-aspect-ratio"
import { Badge } from "@/components/ui/badge"

export default function Artur() {
  return (
    <>
      <div className="flex flex-wrap-reverse gap-5">
        <div className="font-bold">Строчные элементы</div>
        <span>Строчные элементы</span>
        <a href="#">Link</a>
        <b>Текст1</b>
        <i>Текст2</i>
        <strong>Текст3</strong>
        <em>Текст4</em>
        <div className="font-bold">Строчные элементы</div>
        <span>Строчные элементы</span>
        <a href="#">Link</a>
        <b>Текст1</b>
        <i>Текст2</i>
        <strong>Текст3</strong>
        <em>Текст4</em>
        {/* <img src="/path/to/image.jpg" alt="Description" /> */}

      </div>


      <span>-----------------</span>
      <div className="font-bold">Блочные элементы</div>
      <p>Параграф текста</p>
      <div className="flex py-4 w-[500px] h-[400px] font-semibold my-5  justify-center gap-5 items-center bg-slate-500">
      <h1 >Заголовок 1</h1>
      <h2 className="self-start">Заголовок 2</h2>
      <h3>Заголовок 3</h3>
      </div>
      <section></section>
      <ul>
        <li>Элемент списка 1</li>
        <li>Элемент списка 2</li>
        <li>Элемент списка 3</li>
      </ul>
      <header></header>
      <footer></footer>
      <form></form>
    </>
  );
}
