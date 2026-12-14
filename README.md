# ASCII-Art

Автор: Контеев Михаил

Конвертер изображений в ASCII-графику. Рисунок можно открыть в терминале
или в графическом редакторе и сохранить в TXT, ANSI, PNG или BMP.

## Установка

Нужны Python 3.9 или новее и Tkinter.

```bash
python -m pip install -r requirements.txt
```

## Конвертация

Для примера в репозитории есть `applelogo.png`.

```bash
python main.py convert applelogo.png logo.txt -w 100 -H auto --invert
python main.py view logo.txt
```

Цвет можно включить для отдельного файла или для всей папки.

```bash
python main.py convert photo.jpg photo.ansi -w 120 -H 40 --color truecolor --advanced
python main.py batch images results -w 100 -H auto --color 256
```

Ширина (`-w`) и высота (`-H`) задаются в символах. С `-H auto` высота
подбирается по пропорциям картинки с учётом размера символа.

- `--chars " .:-=+*#%@"` задаёт шкалу от тёмных участков к светлым.
- `--invert` меняет порядок символов в шкале.
- `--advanced` повышает контраст и выделяет контуры фильтром Собеля.
- `--color` задаёт режим цвета. По умолчанию используется `mono`,
  для цветного вывода есть `256` и `truecolor`.

Команда `batch` обрабатывает одну папку без подпапок. У файлов с одинаковым
именем, например `cat.jpg` и `cat.png`, совпадёт и имя результата.

## Просмотр и редактирование

```bash
python main.py view photo.ansi
python main.py view photo.ansi --tui
python main.py edit photo.ansi
python main.py edit -w 80 -H 30
```

В терминале стрелки прокручивают рисунок, `+` и `-` меняют масштаб,
`0` возвращает исходный размер, `Home` переводит в начало.
`O` открывает другой файл, `Q` или `Esc` закрывает просмотр.

Редактор открывает текстовые рисунки и обычные изображения.
Без пути к файлу создаётся пустой холст. В панели инструментов есть
карандаш, ластик, заливка, линия и прямоугольник. Расширение файла
при сохранении определяет формат. Для редактирования с сохранением
цветов подходит `.ansi`, для экспорта в картинку — `.png` или `.bmp`.

## Видео

```bash
python main.py video clip.mp4 -w 80 -H 23 --color
```

Видео воспроизводится без звука. Пробел ставит воспроизведение на паузу
и возобновляет его. Стрелки влево и вправо перематывают на 5 секунд.

## Тесты

```bash
python -m pip install -r requirements-dev.txt
python -m coverage run -m unittest discover -s tests
python -m coverage report
```

В Bash можно запустить `bash runtest.sh`. Для тестов Tkinter нужен
графический сеанс.

[Форматы и алгоритмы](readme.txt) · [Структура проекта](structure.txt)
