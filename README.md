# Зачётка · Session Planner

[Русский](#русский) · [English](#english)

## Русский

**Зачётка** — автономный планировщик подготовки к университетским экзаменам. Соберите билеты по курсам, отмечайте выученные и следите за тем, сколько минут в день нужно заниматься до экзамена. Приложение хранит план на вашем компьютере.

### Готовая программа

[Скачайте архив для своей системы](https://github.com/ptxGH/session-planner/releases/latest) и распакуйте его целиком в папку с правом записи. Python уже включён в сборку. Для обновления в Windows и Linux закройте программу и перенесите папку `data` в новую версию.

В сборках с графическим окном для Windows и Linux откройте двойным щелчком **SessionPlanner.exe** или **SessionPlanner** соответственно. Служебный файл `PlannerEngine` запускается автоматически. В Linux нужен графический сеанс с GTK 3 и поддержкой песочницы Chromium. При необходимости разрешите выполнение файла в его свойствах.

В macOS выберите **arm64** для Apple Silicon или **x64** для Intel. Перенесите **Session Planner.app** в «Программы» и откройте двойным щелчком. Приложение не прошло нотариальную проверку Apple. При обновлении с версии 1.1 перенесите файл `data/planner.sqlite3` в `~/Library/Application Support/SessionPlanner/` до первого запуска. Создайте папку, если её ещё нет.

### Запуск из исходного кода

Понадобятся **Python 3.9 или новее** и современный браузер. Клонируйте репозиторий или распакуйте архив в папку с правом записи. Библиотеки для импорта документов входят в комплект. После загрузки проекта можно работать без интернета.

| Система | Как запустить из папки проекта |
| --- | --- |
| Windows | Дважды щёлкните `Start.bat` или выполните `py -3 planner.py` |
| macOS | Откройте `Start.command` или выполните `python3 planner.py` |
| Linux | Выполните `sh start.sh` или `python3 planner.py` |

Если браузер не открылся автоматически, скопируйте в него полный адрес из терминала. Оставьте терминал открытым на время работы. Для завершения нажмите в нём **Ctrl+C**.

### От первой сессии до экзамена

1. **Создайте учебный год**, например 2026–2027, и укажите число сессионных периодов. Добавьте сессию и выберите даты начала и окончания. Зимняя сессия может, например, длиться с 21 декабря 2026 по 15 января 2027. Если расписания ещё нет, оставьте обе даты пустыми.
2. **Добавьте курс** и укажите дату экзамена.
3. **Загрузите билеты** из PDF с текстовым слоем или DOCX (до 16 МиБ на файл) либо введите их вручную. Импорт распознаёт заголовки вроде «Билет № 1» и нумерованные списки. В окне предварительного просмотра билеты разделяются пустой строкой. Для сканов сначала потребуется OCR. Программа сохраняет извлечённый текст, поэтому исходные файлы храните отдельно.
4. **Отмечайте выученные билеты** в чек-листе курса. Используйте поиск и фильтр «К изучению», чтобы выбрать следующий билет.
5. **После экзамена** нажмите «Добавить пересдачу» и выберите более позднюю дату. Кнопка доступна с дня экзамена. Для повторения используется отдельный чек-лист. При отмене пересдачи снова видны исходные отметки.

**Как считается нагрузка.** Дневной темп — сумма минут по непройденным билетам курса, делённая на число оставшихся календарных дней до экзамена, с округлением вверх. Сегодняшний день входит в расчёт, день экзамена исключается. Например, 180 минут на три дня дают 60 минут в день. При назначенной пересдаче расчёт ведётся до её даты по чек-листу повторения.

Время на билет рассчитывается автоматически. Программа отводит по 8 минут на каждый из первых пяти пунктов и добавляет минуту на каждые 12 слов. Результат округляется вверх до 5 минут. Пункты разделяются переносом строки или знаком вопроса. Это приблизительная оценка без учёта сложности темы.

### Хранение и перенос

План, отметки и выбранный в верхней панели язык автоматически сохраняются в `data/planner.sqlite3`. Для резервной копии остановите программу и скопируйте папку `data/`. Для переноса на другой компьютер скопируйте всю папку проекта вместе с `data/`. Python нужен только при запуске из исходников.

При обновлении старого плана с календарными годами группа «2026» отображается как «2026–2027». Чтобы перенести январскую сессию 2026 года, добавьте учебный год «2025–2026» со свободным периодом и выберите его через **Изменить сессию**.

## English

**Session Planner** is an offline study planner for university exams. Organize exam tickets by course, check off the ones you have studied, and see how many minutes a day you need before each exam. The app saves your plan on your computer.

### Ready-to-run downloads

[Download the archive for your system](https://github.com/ptxGH/session-planner/releases/latest) and extract everything to a writable folder. Python is bundled. To upgrade on Windows and Linux, close the app and copy your `data` folder into the new version.

For desktop builds, double-click **SessionPlanner.exe** on Windows or **SessionPlanner** on Linux. The app starts `PlannerEngine` automatically. Linux requires a desktop session with GTK 3 and Chromium sandbox support. If needed, allow execution in the file properties.

On macOS, choose **arm64** for Apple Silicon or **x64** for Intel. Move **Session Planner.app** to Applications and double-click it. The app is not notarized by Apple. To upgrade from version 1.1, copy `data/planner.sqlite3` into `~/Library/Application Support/SessionPlanner/` before first launch. Create the folder if needed.

### Running from source

You need **Python 3.9 or later** and a modern browser. Clone the repository or extract the archive to a folder you can write to. The document import libraries are included. Once you have the project, you can use it offline.

| System | How to start from the project folder |
| --- | --- |
| Windows | Double-click `Start.bat` or run `py -3 planner.py` |
| macOS | Open `Start.command` or run `python3 planner.py` |
| Linux | Run `sh start.sh` or `python3 planner.py` |

If the browser does not open automatically, copy the full address from the terminal into your browser. Select **English** in the header. Keep the terminal open while you study. Press **Ctrl+C** in the terminal to stop the app.

### From your first session to exam day

1. **Create an academic year**, such as 2026–2027, and set the number of exam periods. Add a session and choose its start and end dates. A winter session could run from 21 December 2026 to 15 January 2027. Leave both dates blank if the schedule is still unknown.
2. **Add a course** and set its exam date.
3. **Import exam tickets** from a text-based PDF or DOCX (up to 16 MiB per file), or enter them by hand. The importer recognizes headings such as “Ticket #1” and numbered lists. In the preview, separate tickets with a blank line. Run OCR on scans before import. Keep the original files separately if you need them later: the app stores the extracted text.
4. **Check off completed tickets** in the course checklist. Use search and the **To study** filter to pick the next one.
5. **After the exam**, select **Add retake** and pick a later date. This action becomes available on exam day. Revision has its own checklist. Cancel the retake to return to the original checklist.

**How study time is calculated.** The daily target is the total minutes for unfinished tickets in a course divided by the calendar days left before the exam, rounded up. The calculation includes today and excludes exam day. For example, 180 minutes over three days gives a target of 60 minutes per day. When a retake is scheduled, the daily target uses its date and revision checklist.

Study time is estimated automatically at eight minutes per part for up to five parts, plus one minute per twelve words, rounded up to the nearest five minutes. Line breaks and question marks separate parts. The estimate cannot account for topic difficulty.

### Storage and backups

Your plan, checklist and language preference are saved automatically in `data/planner.sqlite3`. To back up your plan, stop the app and copy the `data/` folder. To move to another computer, copy the entire project folder, including `data/`. Only source builds require a separate Python installation.

When opening a plan from the older calendar-year version, the group “2026” appears as “2026–2027”. To move a January 2026 session, add the academic year “2025–2026” with an available period and select it under **Edit session**.
