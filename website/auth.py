from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from .models import find_user_by_reg, is_user_banned, check_password, has_taken_test, ban_user, can_attempt_test, clear_violations

auth = Blueprint('auth', __name__)


@auth.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        regno = request.form.get('regno', '').strip()
        password = request.form.get('pw', '')
        test_code = request.form.get('code', '').strip()

        user = find_user_by_reg(regno)
        if not user:
            flash('Registration number not found.', 'error')
            return redirect(url_for('auth.login'))

        if not check_password(regno, password):
            flash('Incorrect password.', 'error')
            return redirect(url_for('auth.login'))

        # Teacher flow — role stored in DB, no hardcoded list
        if user.get('role') == 'teacher':
            session['regno'] = regno
            session['role'] = 'teacher'
            return redirect(url_for('teacher.dashboard'))

        # Student flow — test code is required
        if not test_code:
            flash('Please enter a test code.', 'error')
            return redirect(url_for('auth.login'))

        banned, ban_timer = is_user_banned(regno)
        if banned:
            flash(f'You are banned until {ban_timer.strftime("%I:%M %p")}.', 'warning')
            return redirect(url_for('auth.login'))

        question_set = current_app.mongo.db.question_sets.find_one({"code": test_code})
        if not question_set:
            flash('Invalid test code.', 'error')
            return redirect(url_for('auth.login'))

        if not can_attempt_test(regno, test_code, question_set.get('max_attempts', 1)):
            flash('You have already taken this test.', 'warning')
            return redirect(url_for('auth.login'))

        clear_violations(regno, test_code)

        session['regno'] = regno
        session['test_code'] = test_code
        session['test_in_progress'] = True
        session['role'] = 'student'
        return redirect(url_for('views.rules'))

    return render_template('login.html')


@auth.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth.route('/ban/<regno>', methods=['GET'])
def ban(regno):
    """
    Ban a student. Security rules:
    - A student can only ban THEMSELVES (triggered by proctoring engine auto-disqualification)
    - A teacher can ban any student
    - No unauthenticated access
    """
    if 'regno' not in session:
        flash('You need to log in first.', 'error')
        return redirect(url_for('auth.login'))

    # Teachers can ban any student
    if session.get('role') == 'teacher':
        user = find_user_by_reg(regno)
        if not user:
            flash('User not found.', 'error')
            return redirect(url_for('auth.login'))
        ban_user(regno)
        flash(f'User {regno} has been banned.', 'warning')
        return redirect(url_for('auth.login'))

    # Students can only ban themselves (auto-disqualification from proctoring engine)
    if session.get('role') == 'student':
        if session['regno'] != regno:
            flash('Unauthorized action.', 'error')
            return redirect(url_for('auth.login'))
        ban_user(regno)
        session.clear()
        flash('You have been banned due to proctoring violations.', 'warning')
        return redirect(url_for('auth.login'))

    flash('Unauthorized action.', 'error')
    return redirect(url_for('auth.login'))
