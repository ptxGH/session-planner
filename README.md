# Зачётка · Session Planner

[Русский](#русский) · [English](#english)

## Русский

**Зачётка** — автономный планировщик подготовки к университетским экзаменам. Соберите билеты по курсам, отмечайте выученные и следите за тем, сколько минут в день нужно заниматься до экзамена. Приложение открывается в браузере и хранит план на вашем компьютере.

### Запуск

Понадобятся **Python 3.9 или новее** и современный браузер. Клонируйте репозиторий или распакуйте архив в папку с правом записи. Библиотеки для импорта документов входят в комплект. После загрузки проекта можно работать без интернета.

| Система | Как запустить из папки проекта |
| --- | --- |
| Windows | Дважды щёлкните `Start.bat` или выполните `py -3 planner.py` |
| macOS | Откройте `Start.command` или выполните `python3 planner.py` |
| Linux | Выполните `sh start.sh` или `python3 planner.py` |

Если браузер не открылся автоматически, скопируйте в него полный адрес из терминала. Оставьте терминал открытым на время работы. Для завершения нажмите в нём **Ctrl+C**.

### От первой сессии до экзамена

1. **Создайте учебный год**, например 2026–2027, и укажите число сессионных периодов. Добавьте сессию и выберите даты начала и окончания. Зимняя сессия может, например, длиться с 21 декабря 2026 по 15 января 2027. Если расписания ещё нет, оставьте обе даты пустыми.
2. **Добавьте курс** с датой экзамена и обычным временем на один билет. Для пересдачи можно указать вероятность и период.
3. **Загрузите билеты** из PDF с текстовым слоем или DOCX (до 16 МиБ на файл) либо введите их вручную. Импорт распознаёт заголовки вроде «Билет № 1» и нумерованные списки. В окне предварительного просмотра билеты разделяются пустой строкой. Для сканов сначала потребуется OCR. Программа сохраняет извлечённый текст, поэтому исходные файлы храните отдельно.
4. **Отмечайте выученные билеты** в чек-листе курса. Используйте поиск и фильтр «К изучению», чтобы выбрать следующий билет. Для сложного билета можно отдельно увеличить оценку времени.

**Как считается нагрузка.** Дневной темп — сумма минут по непройденным билетам курса, делённая на число оставшихся календарных дней до экзамена, с округлением вверх. Сегодняшний день входит в расчёт, день экзамена исключается. Например, 180 минут на три дня дают 60 минут в день. Резерв на пересдачу рассчитывается отдельно: время полного повторения курса умножается на вероятность пересдачи.

### Хранение и перенос

План, отметки и выбранный в верхней панели язык автоматически сохраняются в `data/planner.sqlite3`. Для резервной копии остановите программу и скопируйте папку `data/`. Для переноса на другой компьютер скопируйте всю папку проекта вместе с `data/`. На новом компьютере также понадобится Python.

При обновлении старого плана с календарными годами группа «2026» отображается как «2026–2027». Чтобы перенести январскую сессию 2026 года, добавьте учебный год «2025–2026» со свободным периодом и выберите его через **Изменить сессию**.

## English

**Session Planner** is an offline study planner for university exams. Organize exam tickets by course, check off the ones you have studied, and see how many minutes a day you need before each exam. The app runs in your browser and saves your plan on your computer.

### Getting started

You need **Python 3.9 or later** and a modern browser. Clone the repository or extract the archive to a folder you can write to. The document import libraries are included. Once you have the project, you can use it offline.

| System | How to start from the project folder |
| --- | --- |
| Windows | Double-click `Start.bat` or run `py -3 planner.py` |
| macOS | Open `Start.command` or run `python3 planner.py` |
| Linux | Run `sh start.sh` or `python3 planner.py` |

If the browser does not open automatically, copy the full address from the terminal into your browser. Select **English** in the header. Keep the terminal open while you study. Press **Ctrl+C** in the terminal to stop the app.

### From your first session to exam day

1. **Create an academic year**, such as 2026–2027, and set the number of exam periods. Add a session and choose its start and end dates. A winter session could run from 21 December 2026 to 15 January 2027. Leave both dates blank if the schedule is still unknown.
2. **Add a course** with its exam date and your usual study time per ticket. You can also set a retake probability and a retake period.
3. **Import exam tickets** from a text-based PDF or DOCX (up to 16 MiB per file), or enter them by hand. The importer recognizes headings such as “Ticket #1” and numbered lists. In the preview, separate tickets with a blank line. Run OCR on scans before import. Keep the original files separately if you need them later: the app stores the extracted text.
4. **Check off completed tickets** in the course checklist. Use search and the **To study** filter to pick the next one. You can increase the time estimate for an individual ticket if it needs more work.

**How study time is calculated.** The daily target is the total minutes for unfinished tickets in a course divided by the calendar days left before the exam, rounded up. The calculation includes today and excludes exam day. For example, 180 minutes over three days gives a target of 60 minutes per day. The separate retake reserve is the time to review the entire course multiplied by the retake probability.

### Storage and backups

Your plan, checklist and language preference are saved automatically in `data/planner.sqlite3`. To back up your plan, stop the app and copy the `data/` folder. To move to another computer, copy the entire project folder, including `data/`. The destination computer also needs Python.

When opening a plan from the older calendar-year version, the group “2026” appears as “2026–2027”. To move a January 2026 session, add the academic year “2025–2026” with an available period and select it under **Edit session**.
