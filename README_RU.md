# ca-certificates

## Обзор

`ca-certificates` предоставляет системный набор доверия, который TLS-совместимые программы используют для проверки цепочек сертификатов. В НАЙС.ОС этот пакет входит в общую схему хранения доверенных сертификатов, которую используют браузеры, пакетные менеджеры и другие сетевые клиенты при проверке HTTPS и других TLS-соединений. В документации НАЙС.ОС также указано, что в пакет могут добавляться дополнительные доверенные корни для совместимости с отдельными российскими сервисами и корпоративными PKI-цепочками, поэтому перед опорой на этот факт его нужно сверить с текущей политикой. (<a href="https://niceos.ru/site/package-view?id=1428" target="_blank" rel="noopener noreferrer">niceos.ru</a>)

## Назначение и типовые сценарии использования

Типовые сценарии использования:

- проверка HTTPS-соединений из CLI-утилит и приложений;
- предоставление системного хранилища доверия для рабочих станций и серверов;
- добавление или удаление локальных доверенных корней для внутренних сервисов;
- поддержание соответствия между данными доверия в дистрибутиве и источниками upstream. (<a href="https://fedoraproject.org/wiki/Features/SharedSystemCertificates%3ATesting" target="_blank" rel="noopener noreferrer">fedoraproject.org</a>)

Типовые группы пользователей:

- администраторы, которые управляют системными доверенными корнями;
- разработчики, которым нужна предсказуемая TLS-проверка в приложениях и CI-задачах;
- специалисты по безопасности, которые проверяют изменения в trust store и политике сертификатов;
- сопровождающие CI/CD, которым важны воспроизводимые сборки RPM и стабильное поведение доверия;
- обычные пользователи рабочих станций, для которых сетевые приложения зависят от системного хранилища сертификатов. (<a href="https://fedoraproject.org/wiki/Features/SharedSystemCertificates%3ATesting" target="_blank" rel="noopener noreferrer">fedoraproject.org</a>)

## Upstream-проект

Источник данных о доверенных CA обычно находится вне этого dist-git репозитория. В документации Fedora для семейства `ca-certificates` upstream-ориентиром служат политика и списки сертификатов Mozilla, а документация Red Hat описывает рабочий процесс `update-ca-trust`, который управляет системным trust store. Если в НАЙС.ОС есть локальные изменения политики доверия, перед обновлением нужно проверить точный upstream-источник и локальный дельта-набор. (<a href="https://fedoraproject.org/wiki/CA-Certificates" target="_blank" rel="noopener noreferrer">fedoraproject.org</a>)

## Содержимое dist-git репозитория

Этот репозиторий является RPM dist-git для `ca-certificates` и обычно содержит следующие части:

- `SPECS/` — spec-файлы RPM и логика упаковки;
- `SOURCES/` — метаданные и файлы-манифесты для отслеживания импортируемых upstream-данных;
- `METADATA/` — служебные метаданные репозитория;
- `SBOM/` — материалы software bill of materials, если они предусмотрены рабочим процессом упаковки.

Крупные upstream-архивы исходников намеренно не хранятся в этом Git-репозитории. Вместо этого репозиторий использует манифесты в `SOURCES/`, чтобы контролировать целостность импортированных данных без хранения больших бинарных payload-файлов в Git. (<a href="https://packages.niceos.ru/?path=niceos%2F5.2%2Fsrpm" target="_blank" rel="noopener noreferrer">packages.niceos.ru</a>)

## Политика хранения исходных файлов и контроля целостности

Для этого пакета контроль целостности ведётся через манифесты в `SOURCES/`, а не через хранение больших архивов исходников в Git. Сопровождающим следует считать манифест основным источником истины для импортированных исходных данных и проверять, что обновлённое содержимое соответствует ожидаемому upstream-снимку и локальной упаковочной политике. Нельзя считать обновление безопасным только потому, что пакет продолжает собираться. (<a href="https://packages.niceos.ru/?path=niceos%2F5.2%2Fsrpm" target="_blank" rel="noopener noreferrer">packages.niceos.ru</a>)

## Замечания по сопровождению в НАЙС.ОС

Перед обновлением пакета сопровождающим НАЙС.ОС следует проверить:

- не изменились ли upstream-списки доверия, локальная политика доверия или скрипты упаковки;
- соответствуют ли локальные добавления и удаления доверенных корней политике НАЙС.ОС;
- не требуется ли регенерация `SPECS/`, `SOURCES/`, `METADATA/` или `SBOM/`;
- сохраняется ли корректная установка, обновление и обновление trust store;
- не зависит ли какой-либо пакет дистрибутива от стабильной структуры системного хранилища доверия;
- не затрагивает ли изменение пользователей, которые опираются на локальные или корпоративные CA. Если ожидаемое влияние неясно, это нужно проверить до выпуска обновления. (<a href="https://fedoraproject.org/wiki/Features/SharedSystemCertificates%3ATesting" target="_blank" rel="noopener noreferrer">fedoraproject.org</a>)

Практические риски, которые стоит учитывать:

- удаление сертификата, который всё ещё нужен внутренней инфраструктуре;
- добавление доверенных корней, расширяющее доверие сильнее, чем планировалось;
- несовпадение между содержимым пакета и инструментами системного trust store;
- дрейф упаковки, когда upstream-данные меняются, а локальная политика не пересматривается. (<a href="https://fedoraproject.org/wiki/Features/SharedSystemCertificates%3ATesting" target="_blank" rel="noopener noreferrer">fedoraproject.org</a>)

## Контрольный список сборки и проверки

Используйте этот список при пересборке или проверке изменений:

- сверить манифест исходников в `SOURCES/` с тем содержимым, которое действительно планируется импортировать;
- просмотреть изменения spec-файла на предмет установки trust store и размещения файлов;
- собрать SRPM и RPM в ожидаемой среде сборки НАЙС.ОС;
- установить собранный пакет в чистую тестовую среду;
- пройти путь обновления trust store, который использует пакет или его вспомогательные скрипты;
- проверить, что пример TLS-клиента читает системное хранилище доверия;
- проверить, что локальные добавления доверенных корней продолжают работать как задумано;
- убедиться, что в payload пакета не попали лишние файлы;
- если присутствуют метаданные репозитория и SBOM, проверить их согласованность с содержимым пакета. (<a href="https://fedoraproject.org/wiki/Features/SharedSystemCertificates%3ATesting" target="_blank" rel="noopener noreferrer">fedoraproject.org</a>)

## Ссылки

- Страница пакета НАЙС.ОС: <a href="https://niceos.ru/packages/ca-certificates" target="_blank" rel="noopener noreferrer">ca-certificates</a>
- Информация о пакете НАЙС.ОС: <a href="https://niceos.ru/site/package-view?id=1428" target="_blank" rel="noopener noreferrer">ca-certificates</a>
- Список RPM-пакетов НАЙС.ОС: <a href="https://packages.niceos.ru/?path=niceos%2F5.2%2Fsrpm" target="_blank" rel="noopener noreferrer">NiceOS RPM Repository</a>
- Заметки Fedora по CA certificate package: <a href="https://fedoraproject.org/wiki/CA-Certificates" target="_blank" rel="noopener noreferrer">CA-Certificates</a>
- Проверка shared system certificates: <a href="https://fedoraproject.org/wiki/Features/SharedSystemCertificates%3ATesting" target="_blank" rel="noopener noreferrer">Features/SharedSystemCertificates:Testing</a>
- Рекомендации Red Hat по добавлению CA в trust store: <a href="https://access.redhat.com/solutions/5868401" target="_blank" rel="noopener noreferrer">How to update a CA certificate on Red Hat Enterprise Linux 7 and later</a>

## English documentation

- Английская версия: [README.md](README.md)

## Примечания к dist-git репозиторию

- Репозиторий пакета: `rpms/ca-certificates`
- Ветка НАЙС.ОС: `niceos-5.2`
- Этот README намеренно остаётся стабильным и не содержит EVR, хэши исходных архивов или lock-хэши.
