from flask import Flask, render_template, redirect, url_for, flash, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Employee, Settlement, Promotion, AuditLog, Decision
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            # Log action
            log = AuditLog(user_id=user.id, action='Login', details='User logged in successfully')
            db.session.add(log)
            db.session.commit()
            return redirect(url_for('dashboard'))
        else:
            flash('اسم المستخدم أو كلمة المرور غير صحيحة', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    stats = {
        'employees': Employee.query.count(),
        'settlements_pending': Settlement.query.filter_by(status='pending').count(),
        'promotions_due': Promotion.query.filter_by(status='pending').count(), # This is simplified
        'decisions': Decision.query.count()
    }
    return render_template('dashboard.html', stats=stats)

# --- Employee Management ---
@app.route('/employees')
@login_required
def employee_list():
    employees = Employee.query.all()
    return render_template('employee_list.html', employees=employees)

@app.route('/employees/new', methods=['GET', 'POST'])
@login_required
def employee_create():
    if request.method == 'POST':
        # Add logic to create employee
        new_emp = Employee(
            full_name=request.form['full_name'],
            national_id=request.form['national_id'],
            job_title=request.form['job_title'],
            department=request.form['department'],
            qualification=request.form['qualification'],
            grade=request.form['grade'],
            hire_date=datetime.strptime(request.form['hire_date'], '%Y-%m-%d')
        )
        db.session.add(new_emp)
        db.session.commit()
        flash('تم إضافة الموظف بنجاح', 'success')
        return redirect(url_for('employee_list'))
    return render_template('employee_form.html')

# --- Settlements ---
@app.route('/settlements')
@login_required
def settlement_list():
    settlements = Settlement.query.all()
    return render_template('settlement_list.html', settlements=settlements)

@app.route('/settlements/new', methods=['GET', 'POST'])
@login_required
def settlement_create():
    if request.method == 'POST':
        # Logic for new settlement
        new_settlement = Settlement(
            employee_id=request.form['employee_id'],
            type=request.form['type'],
            description=request.form['description']
        )
        db.session.add(new_settlement)
        db.session.commit()
        flash('تم تقديم طلب التسوية بنجاح', 'success')
        return redirect(url_for('settlement_list'))
        
    employees = Employee.query.all()
    return render_template('settlement_form.html', employees=employees)

# --- Promotions ---
@app.route('/promotions')
@login_required
def promotion_list():
    promotions = Promotion.query.all()
    return render_template('promotion_list.html', promotions=promotions)

# --- Committee Management ---
@app.route('/committee/meetings')
@login_required
def meeting_list():
    from models import CommitteeMeeting # Import here to avoid circular if any
    meetings = CommitteeMeeting.query.all()
    return render_template('meeting_list.html', meetings=meetings)

@app.route('/committee/meetings/new', methods=['GET', 'POST'])
@login_required
def meeting_create():
    from models import CommitteeMeeting
    if request.method == 'POST':
        new_meeting = CommitteeMeeting(
            title=request.form['title'],
            date=datetime.strptime(request.form['date'], '%Y-%m-%dT%H:%M'),
            status='scheduled'
        )
        db.session.add(new_meeting)
        db.session.commit()
        flash('تم جدولة الاجتماع بنجاح', 'success')
        return redirect(url_for('meeting_list'))
    return render_template('meeting_form.html')

# --- Decisions & Reports ---
@app.route('/decisions')
@login_required
def decision_list():
    decisions = Decision.query.all()
    # If no decisions in DB, let's create some mock ones for display
    if not decisions:
        mock_decisions = [
            {'id': 101, 'title': 'قرار ترقية رقم 101 لسنة 2026', 'type': 'ترقية', 'date': datetime.now(), 'employee_name': 'أحمد محمد'},
            {'id': 102, 'title': 'قرار تسوية وضع رقم 102 لسنة 2026', 'type': 'تسوية', 'date': datetime.now(), 'employee_name': 'سارة علي'}
        ]
        return render_template('decision_list.html', decisions=mock_decisions, is_mock=True)
    return render_template('decision_list.html', decisions=decisions, is_mock=False)

@app.route('/decisions/print/<int:id>')
@login_required
def print_decision(id):
    # Mock decision for demo
    decision = {
        'id': id,
        'title': 'قرار ترقية رقم 123 لسنة 2026',
        'content': 'بناءً على محضر اجتماع لجنة شؤون الموظفين رقم (4) المنعقد بتاريخ 2026/01/05...',
        'employee_name': 'أحمد محمد',
        'date': datetime.now().strftime('%Y-%m-%d'),
        'type': 'ترقية استثنائية'
    }
    return render_template('print_decision.html', decision=decision)

# --- Setup Database ---
@app.cli.command("init-db")
def init_db():
    db.create_all()
    # Create default admin user if not exists
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', email='admin@example.com', full_name='System Admin', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Database initialized and admin user created.")
    else:
        print("Database already initialized.")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Create default admin user if not exists for convenience during dev
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', email='admin@example.com', full_name='System Admin', role='admin')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)
