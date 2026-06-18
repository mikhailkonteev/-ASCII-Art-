# ASCII-Art converter

Автор: Контеев Михаил

Программа преобразует цветные изображения в ASCII-art: переводит картинку в
grayscale, масштабирует ее до заданного размера в символах и сохраняет
результат в текстовый файл.

## Возможности

- конвертация одного изображения;
- пакетная обработка папки с изображениями;
- настройка ширины и высоты результата;
- настройка шкалы символов;
- инверсия яркости;
- простой Tkinter-просмотрщик;
- обработка ошибок без Traceback в обычном режиме;
- модульные тесты и покрытие выше 80%.

## Запуск

```bash
pip install -r requirements.txt
python main.py convert applelogo.png output.txt --width 120 --height 60
python main.py view output.txt
```

Пакетный режим:

```bash
python main.py batch images ascii_output --width 100 --height 50
```

Справка:

```bash
python main.py --help
python main.py convert --help
python main.py batch --help
python main.py view --help
```

## Тесты

```bash
pip install -r requirements-dev.txt
python -m unittest discover -s tests
python -m coverage run --source ascii_art -m unittest discover -s tests
python -m coverage report
```

Текущее покрытие: 88%. Графический просмотрщик исключен из отчета покрытия через
`.coveragerc`, так как автоматическими тестами проверяется логика приложения и CLI.

Подробное описание для сдачи находится в `readme.txt`, структура проекта - в
`structure.txt`.
