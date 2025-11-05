# StaffManager Bot

<div align="center">

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
<img src="https://img.shields.io/badge/Telegram Bot-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram">
<br/>
<img src="https://img.shields.io/badge/version-1.0.0-blue" alt="Version">
<img src="https://img.shields.io/badge/license-MIT-green" alt="License">

</div>

## 🇬🇧 English

**StaffManager Bot: Your Automated HR Assistant**

StaffManager Bot is a sophisticated Telegram bot designed to simplify and secure your employee database management. It empowers administrators to efficiently manage user access, edit employee records, and ensure data integrity.

### 🚀 Key Features

*   **📊 Centralized Employee Database:** Easy access to all personnel information.
*   **👨‍💻 Granular Access Control:** Register users with different permission levels (view, edit, admin).
*   **👤 Employee Lifecycle Management:** Create, view, and edit detailed employee cards.
*   **📅 Proactive Certification Tracking:** Get alerts on expiring certificates and easily identify their owners.
*   **🛡️ Robust Security:** Manage user status with ban/unban functionality or by denying registration.
*   **✅ Precision Editing:** Avoid errors with ID-confirmation prompts when editing records of employees with similar names.

### 🛠️ Installation & Deployment

1.  Clone the repository and install dependencies:
    ```bash
    git clone https://github.com/DavLivesey/StaffManager-Bot.git
    cd StaffManager-Bot
    pip install -r requirements.txt
    ```
2.  Configure your environment variables in `.env` file (as an example, you can use template_env.).

**You can launch the bot in two ways:**

*   **Manual Start:**
    ```bash
    python app.py
    ```

*   **As a System Service (Recommended for production):**
    Copy the `matrix_bot.service` file to your systemd directory and enable the service.
    ```bash
    sudo cp matrix_bot.service /etc/systemd/system/
    sudo systemctl enable matrix_bot.service
    sudo systemctl start matrix_bot.service
    ```

---

## 🇷🇺 Русский

**StaffManager Bot: Ваш автоматизированный HR-помощник**

StaffManager Bot — это мощный Telegram-бот, созданный для упрощения и защиты управления вашей базой данных сотрудников. Он позволяет администраторам эффективно управлять доступом пользователей, редактировать записи сотрудников и обеспечивать целостность данных.

### �️ Ключевые возможности

*   **📊 Централизованная база данных сотрудников:** Легкий доступ ко всей персонализированной информации.
*   **👨‍💻 Гибкий контроль доступа:** Регистрируйте пользователей с разными уровнями прав (просмотр, редактирование, админ).
*   **👤 Управление данными сотрудников:** Создавайте, просматривайте и редактируйте подробные карточки сотрудников.
*   **📅 Отслеживание сертификатов:** Получайте уведомления об истекающих сроках действия сертификатов и легко находите их владельцев.
*   **🛡️ Безопасность:** Управляйте статусом пользователей с помощью функций бана/разбана или простого отказа в регистрации.
*   **✅ Точное редактирование:** Избегайте ошибок с запросом подтверждения по ID при редактировании записей однофамильцев.

### 🛠️ Установка и Запуск

1.  Клонируйте репозиторий и установите зависимости:
    ```bash
    git clone https://github.com/DavLivesey/StaffManager-Bot.git
    cd StaffManager-Bot
    pip install -r requirements.txt
    ```
2.  Настройте переменные окружения в файле `.env` (в качестве примера можно использовать template_env).

**Запустить бота можно двумя способами:**

*   **Ручной запуск:**
    ```bash
    python app.py
    ```

*   **В качестве системного сервиса (Рекомендуется для продакшена):**
    Скопируйте файл `matrix_bot.service` в директорию systemd и активируйте сервис.
    ```bash
    sudo cp matrix_bot.service /etc/systemd/system/
    sudo systemctl enable matrix_bot.service
    sudo systemctl start matrix_bot.service
    ```

---
### 📄 License / Лицензия
This project is licensed under the MIT License.
Этот проект лицензирован по лицензии MIT.