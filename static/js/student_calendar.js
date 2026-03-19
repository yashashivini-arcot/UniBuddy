let currentYear = 2026;
let currentMonth = new Date().getMonth();
let bookingsData = {};

const monthNames = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
];

async function fetchBookings() {
    try {
        const response = await fetch('/api/venue-bookings');
        const data = await response.json();
        bookingsData = data.bookings;
        renderCalendar();
    } catch (error) {
        console.error('Error fetching bookings:', error);
    }
}

function toggleCalendar() {
    const overlay = document.getElementById('calendarOverlay');
    overlay.classList.toggle('active');
    if (overlay.classList.contains('active')) {
        fetchBookings();
    }
}

function closeCalendarOutside(event) {
    if (event.target.id === 'calendarOverlay') {
        toggleCalendar();
    }
}

function changeMonth(delta) {
    currentMonth += delta;
    if (currentMonth < 0) {
        currentMonth = 11;
        currentYear--;
    } else if (currentMonth > 11) {
        currentMonth = 0;
        currentYear++;
    }
    renderCalendar();
}

function renderCalendar() {
    const calendarGrid = document.getElementById('calendarGrid');
    const calendarMonth = document.getElementById('calendarMonth');
    
    // Update header
    calendarMonth.textContent = `${monthNames[currentMonth]} ${currentYear}`;
    
    // Clear existing days (keep day names)
    const dayNames = ['S', 'M', 'T', 'W', 'T', 'F', 'S'];
    calendarGrid.innerHTML = '';
    dayNames.forEach(name => {
        const div = document.createElement('div');
        div.className = 'cal-day-name';
        div.textContent = name;
        calendarGrid.appendChild(div);
    });

    const firstDay = new Date(currentYear, currentMonth, 1).getDay();
    const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();
    const today = new Date();

    // Add empty slots for previous month
    for (let i = 0; i < firstDay; i++) {
        calendarGrid.appendChild(document.createElement('div'));
    }

    // Add days
    for (let day = 1; day <= daysInMonth; day++) {
        const dateStr = `${currentYear}-${String(currentMonth + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        const dayDiv = document.createElement('div');
        dayDiv.className = 'cal-date';
        dayDiv.textContent = day;

        if (currentYear === today.getFullYear() && currentMonth === today.getMonth() && day === today.getDate()) {
            dayDiv.classList.add('today');
        }

        if (bookingsData[dateStr]) {
            dayDiv.classList.add('booked');
        }

        dayDiv.onclick = () => showBookings(dateStr, day);
        calendarGrid.appendChild(dayDiv);
    }
}

function showBookings(dateStr, dayNum) {
    const selectedDateText = document.getElementById('selectedDateText');
    const bookingsList = document.getElementById('bookingsList');
    
    selectedDateText.textContent = `${dayNum} ${monthNames[currentMonth]} ${currentYear}`;
    bookingsList.innerHTML = '';

    const dayBookings = bookingsData[dateStr];
    if (dayBookings && dayBookings.length > 0) {
        dayBookings.forEach(venue => {
            const item = document.createElement('div');
            item.className = 'booking-item';
            item.textContent = `${venue} is booked`;
            bookingsList.appendChild(item);
        });
    } else {
        const empty = document.createElement('div');
        empty.className = 'no-bookings';
        empty.textContent = 'No venues booked on this date.';
        bookingsList.appendChild(empty);
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // We don't fetch immediately to save resources, toggleCalendar will fetch.
});
