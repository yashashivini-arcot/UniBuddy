# UniBuddy - Campus Resource Management System (CRMS) 🏫

UniBuddy is a modern, web-based platform designed for **Anurag University** to streamline the management of campus resources. It provides a centralized hub for students, coordinators, and administrators to handle venue bookings, equipment requests, library borrowing, and mental wellness appointments.

## 🚀 Key Features

*   **Modern Landing Page**: A professional and minimal starting point for all users.
*   **Venue Booking**: Seamlessly reserve auditoriums, seminar halls, and labs.
*   **Equipment Management**: Real-time tracking of resource availability with automated restocking.
*   **Library Hub**: Browse and reserve books in advance.
*   **Mental Wellness**: Schedule appointments with professional therapists.
*   **Request Tracker**: Monitor the real-time status of all your submissions.
*   **Calendar Integration**: Interactive bot and calendar for session tracking.

## 🛠️ Tech Stack

*   **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-Login
*   **Database**: SQLite (Development) / PostgreSQL (Production ready)
*   **UI/UX**: Vanilla HTML5, CSS3 (Modern Dark Theme), JavaScript

## 📦 Installation & Local Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/[YourUsername]/CRMS-project.git
   cd CRMS-project
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database and run the app**:
   The database will be automatically created on your first run.
   ```bash
   python app.py
   ```

5. **Visit the site**:
   Go to `http://127.0.0.1:5000` in your browser.

## 📁 Project Structure

*   `app.py`: Main application logic and routing.
*   `models.py`: Database schema and service layer.
*   `templates/`: HTML headers and pages.
*   `static/`: CSS styling, JavaScript, and venue images.
*   `instance/`: Local database storage.

## 🛡️ License

Built with love for the students and faculty of Anurag University.
Developed by **Arcot Yashashivini**.
