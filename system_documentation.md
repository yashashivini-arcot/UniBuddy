# Campus Resource Management System (CRMS) - System Documentation

## 1. Frontend Documentation (Newly Added Features)

### 1.1 Request Rejection Flow with Reasons
- **Purpose**: To provide students and coordinators with actionable feedback when their venue or equipment requests are denied by administrators.
- **UI Components Added**: 
  - A hidden comment box appears in the Admin dashboard when clicking "Reject" on a request.
  - A red "Rejected" status badge with the specific reason displayed underneath in the Student and Coordinator "My Requests Status" dashboards.
- **User Interaction Flow**: Admin clicks "Reject" -> A text area drops down -> Admin types reason and submits -> User logs in and visits "My Requests Status" -> User sees the specific reason their request was denied.
- **Backend Communication**: The rejection form POSTs to `/admin/update-request/<req_type>/<req_id>` with the `action=Reject` payload and the `rejection_reason` string.

### 1.2 Coordinator Event Reports
- **Purpose**: To allow coordinators to log and store evidence of completed events for post-event tracking.
- **UI Components Added**: 
  - A structured submission form (`coordinator-event-reports.html`) capturing Event Name, Venue, Date, Organizer, and a Google Drive link.
  - A feed/list below the form displaying previously submitted reports with a clickable "View Report" button.
- **User Interaction Flow**: Coordinator navigates to "Miscellaneous" -> "Event Reports" -> fills out the form -> clicks Submit -> sees their report instantly appear in the historical list below.
- **Backend Communication**: The form POSTs to `/coordinator/event-reports`. The backend saves the `EventReport` to the database and re-renders the template, passing the updated list of reports back to the UI.

### 1.3 Equipment Return & Restocking Handover
- **Purpose**: To accurately track the real-time physical inventory of equipment by restoring stock counts when items are returned post-event.
- **UI Components Added**: 
  - A "Mark Returned" checkbox next to "Approved" equipment requests in the Admin dashboard.
  - Dynamic "Availability" progress bars that visually warn the admin (turns red) when stock drops below 25%.
- **User Interaction Flow**: Admin approves equipment (stock drops) -> Event finishes -> Student returns equipment -> Admin checks the "Mark Returned" box -> Box disables itself to show completion -> The stock availability bar instantly refills.
- **Backend Communication**: Ticking the checkbox triggers an immediate POST request triggering the `Return` action. The backend finds the `Equipment` row, adds the `quantity` back to `total_quantity`, and sets `is_returned=True`.

### 1.4 Dynamic Equipment Dropdown
- **Purpose**: To ensure the student and coordinator booking forms accurately reflect the exact equipment currently configured in the database, avoiding hardcoded lists.
- **UI Components Modified**: The equipment selection `<select>` dropdown in `student-form.html` and `coordinator-form.html`.
- **User Interaction Flow**: User opens the Equipment Booking request form -> The dropdown dynamically fetches all valid equipment categories available in the university.
- **Backend Communication**: When the `/student/equipment-request` route is accessed via GET, the backend runs `Equipment.query.all()` and passes the list to Jinja, which iterates over it to build the `<option>` tags.

### 1.5 Coordinator Venue Overview
- **Purpose**: To give coordinators visual context (photos, capacity, descriptions) of campus venues before they dive into the booking form.
- **UI Components Modified**: Connected the existing `venue-overview-coordinator.html` to the dashboard routing flow.
- **User Interaction Flow**: Coordinator clicks "Venue Booking" from dashboard -> They land on the visual Venue Overview grid -> They click "Book Now" under a specific hall -> They are taken to the structured booking form.

### 1.6 Admin Booking Rules
- **Purpose**: To provide a centralized guideline manual for administrators to adhere to when approving or rejecting student requests.
- **UI Components Added**: A static, structured text page accessible from the Admin "Miscellaneous" section.

---

## 2. Backend Documentation

The backend is built entirely using Python and the **Flask** micro-framework. It follows an MVC-like pattern (Model-View-Template) where `app.py` acts as the Controller.

### Flask Routes Used
The system uses modular routing segmented by user roles:
- **Authentication**: `/login`, `/register`, `/logout`
- **Student Routes**: `student_dashboard`, `submit_venue_request`, `submit_equipment_request`, `submit_library_request`
- **Coordinator Routes**: Similar to students but includes `/coordinator/event-reports` and `/coordinator/venue-overview`.
- **Admin Routes**: `/admin/dashboard`, `/admin/manage-venues`, `/admin/manage-equipment`, `/admin/rejected_requests`.

### Request Handling Logic
The core logic relies on checking the HTTP Method (`GET` vs `POST`):
- `GET` requests fetch data from the database (e.g., retrieving all pending `VenueRequest` rows) and pass them to the `render_template` function.
- `POST` requests extract data using `request.form.get()`. 

### Form Processing & Data Validation
When forms are submitted, the backend intercepts the payloads. Example: When processing an equipment request:
1. It validates that the requested quantity is an integer.
2. It queries the `Equipment` matching the request.
3. It performs a logical check: `if qty > equipment.total_quantity:` to prevent overbooking.
4. If valid, it constructs the `EquipmentRequest` object and commits it to the database.

### Module Interactions
Modules interact via the shared database layer. For example, when the Admin module updates an `EquipmentRequest` to `Approved`:
1. The Admin route calculates the stock deduction.
2. It mutates the `Equipment` master table.
3. When the Student module subsequently fetches the equipment form, it reads from that newly updated `Equipment` master table, preventing future students from booking out-of-stock items.

---

## 3. Database Documentation

The system utilizes a relational database architecture. For local development and demo purposes, the project is configured to run on **SQLite** (stored in `instance/crms.db`). However, the architecture is fully production-ready for **MySQL**; the Python code interfaces with the database entirely through the **SQLAlchemy ORM (Object-Relational Mapper)**, keeping the logic engine-agnostic.

### Database Schema Overview
The schema is highly normalized, separating core entities (Users, Vehicles, Venues) from transactional entities (Requests, Bookings, Reports) using Foreign Key relationships.

### Entities & Tables Used
- `users`: Core authentication table (`id`, `username`, `password`, `role`, `name`, `department`).
- `equipment`: Master inventory tracker (`id`, `name`, `total_quantity`, `initial_quantity`).
- `venues`: Master catalog of physical spaces (`id`, `name`, `category`, `capacity`).
- `venue_requests`: Tracks venue booking lifecycles (`id`, `user_id` [FK], `event_name`, `status`, `rejection_reason`).
- `equipment_requests`: Tracks equipment lending (`id`, `user_id` [FK], `equipment_type`, `quantity`, `status`, `is_returned`).
- `event_reports`: Post-event logs (`id`, `coordinator_id` [FK], `drive_link`).

### Table Relationships
- **One-to-Many**: A `User` can have multiple `VenueRequest`, `EquipmentRequest`, and `EventReport` records. This is enforced via schema relationships like `user_id = db.Column(db.Integer, db.ForeignKey('users.id'))`.
- When an admin queries requests, SQLAlchemy uses relational backrefs to fetch the `requester.name` dynamically without storing the name redundantly in every request table.

### CRUD Operations
- **Create**: Forms construct Python models `new_req = LibraryRequest(...)` and execute `db.session.add(new_req)`.
- **Read**: Dashboards fetch data using filters like `EventReport.query.filter_by(coordinator_id=current_user.id).all()`.
- **Update**: Approving a request involves fetching the row, mutating the property (`req.status = 'Approved'`), and calling `db.session.commit()`.
- **Delete**: Rarely executed. The system enforces "soft-deletes" or updates statuses to `Rejected` to maintain historical audit logs.

---

## 4. Technology Concepts Explanation

### Technology Stack Details

| Technology | Purpose | Version |
| :--- | :--- | :--- |
| **Python** | Logic Backbone | 3.12.10 |
| **Flask** | Web Micro-framework | 3.1.3 |
| **SQLAlchemy** | Database ORM | 2.0.48 |
| **Flask-SQLAlchemy** | SQLAlchemy Integration | 3.1.1 |
| **Flask-Login** | Session Management | 0.6.3 |
| **Werkzeug** | WSGI Utilities | 3.1.6 |
| **Jinja2** | HTML Templating | 3.1.6 |
| **Pillow** | Image Optimization | 12.1.1 |

### Python
- **What it is**: A high-level, interpreted, general-purpose programming language known for readability.
- **Why it is used**: Acts as the backbone logic parser for the server. It handles all complex operations.
- **How it works**: it processes the incoming network requests, executes logical branches (like checking stock availability), and talks to the database.
- **Example**: Using Python datetime libraries to calculate schedules or enforcing user access rules natively in `app.py`.

### Flask
- **What it is**: A lightweight Python web micro-framework.
- **Why it is used**: It provides the essential tools to build web apps (routing, request handling) without forcing strict, bloated directory structures.
- **How it works**: It maps URL endpoints (like `/login`) to specific Python functions via decorators.
- **Example**: `@app.route('/student/form') def logic(): ...`

### Flask-Login
- **What it is**: A session management plugin inherently tied to Flask.
- **Why it is used**: To handle the complex security logic behind logging people in, keeping their session active via browser cookies, and logging them out securely.
- **How it works**: Wraps sensitive routes with `@login_required` to prevent unauthorized access and exposes a global `current_user` object.
- **Example**: Securing the admin panel by verifying `if current_user.role != 'Admin': return redirect(...)`.

### MySQL / Relational Databases
- **What it is**: A ubiquitous relational database management system using structured query language (SQL).
- **Why it is used**: Provides permanent, structured, and rapidly queryable data persistence.
- **How it works**: Data is strictly stored in intersecting rows and columns inside predetermined tables.
- **Example**: Storing the list of university users securely so their accounts survive server reboots.

### SQL Queries & Object Relational Mapping (ORM)
- **What it is**: SQL is the foundational language used to talk to databases (e.g., `SELECT * FROM users`). ORM is the technology that builds those strings automatically.
- **Why it is used / How it works**: Instead of writing raw SQL strings, this project uses an ORM (SQLAlchemy). The ORM translates pure object-oriented Python code into secure SQL queries beneath the surface, inherently protecting against injection attacks and allowing for dynamic relationship tracking.
- **Example**: The Python code `Equipment.query.filter_by(name='Projector').first()` is parsed by the ORM into the raw SQL query `SELECT * FROM equipment WHERE name = 'Projector' LIMIT 1;`.

### Jinja Templating
- **What it is**: A server-side templating engine designed for Python.
- **Why it is used**: To inject dynamic data (like a user's name or a list of database queries) into static HTML files right before sending them to the browser.
- **How it works**: Uses bracket syntax like `{{ variable }}` or `{% for loop %}` inside HTML files.
- **Example**: `{% if req.status == 'Approved' %} <green layout HTML> {% endif %}` allows the UI to change colors logically based on database data.

### HTML, CSS, JavaScript
- **What they are**: HTML provides page structure, CSS provides visual styling (colors, grid layouts, animations), and JavaScript provides client-side interactivity in the browser.
- **How they work in this system**: HTML forms collect and map user data. Custom CSS ensures the application matches the university's aesthetic. Small amounts of vanilla JavaScript handle client-side dynamic toggles without reloading the entire page.
- **Example**: JavaScript toggling the display of the hidden "Rejection Reason" input box block when an admin clicks the "Reject" button.

---

## 5. System Workflow

The architecture of the Campus Resource Management System follows a strict, secure pipeline from the user's browser down to the database and back.

1. **User Login & Session Instantiation**: 
   A user accesses the portal and submits their credentials. The Flask backend queries the database for matching criteria. If successful, `Flask-Login` issues a secure, encrypted session cookie to the browser. The system assesses the internal parameter rules of the individual's `role` constraint (Student, Coordinator, or Admin) and conditionally routes them to their respective dashboard interface.

2. **Booking Process (Event Generation)**: 
   A student navigates to the Venue Booking form. The server dynamically queries the active database tables to inject the available venues into the HTTP dropdown via Jinja templating. The student fills out the event details and submits. The server intercepts the `POST` payload, validates the form inputs organically, and parses it into a new transaction. A `VenueRequest` row is successfully appended to the relational database with a system-locked status of `Pending`.

3. **Equipment Resource Logic Flow**: 
   While formulating equipment provisions, an additional logical gatekeeping architecture executes. When the user requests specific hardware, the Python backend queries the `Equipment` tracking table. `if requested_quantity > available_quantity` evaluates to true, the system aborts the transactional database commit, raises a preemptive "Insufficient Stock" flash message gracefully to the interface, and securely halts the application flow.

4. **Administrative Validation Pipeline**: 
   The Administrator authenticates into the backend, validated via a robust role-check algorithm. They engage with an aggregated master dashboard rendering all unmapped `Pending` requests. 
   - If a request meets validation standards, they actuate the `Approve` endpoint. The controller systematically alters the request metadata to `Approved` and triggers a mathematical inventory depletion operation on the master `Equipment` tracking tables permanently.
   - If they execute a `Reject` payload, they are obligated to provide a specific rejection motive. The controller transitions the status constraint to `Rejected`, visually archiving it from the primary queue mapping arrays but ensuring the detailed context surfaces successfully on the specific user's dashboard tracker via table relationship lookups.

5. **Restoration & Archiving Execution**:
   Post-event validation is processed via Coordinators appending structured Event Reports incorporating Drive Links to solidify permanent activity logs. Upon the physical return of hardware assets, Administrators trigger the logical "Return" handler endpoint. This invokes a synchronized mathematical addition restoring values directly to the master equipment parameters, seamlessly completing the localized lifecycle of the resources and guaranteeing pristine dynamic availability for concurrent utilization frameworks.
