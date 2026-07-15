import os
import csv
import io
from datetime import datetime, timedelta
from celery_app import celery_app
from models import (
    db,
    User,
    StudentProfile,
    CompanyProfile,
    PlacementDrive,
    Application,
    Offer,
    Interview,
    Notification
)

# -------------------------------------------------------------
# 1. Export Student Applications Task
# -------------------------------------------------------------
@celery_app.task(name="tasks.export_student_applications")
def export_student_applications(student_profile_id, user_id):
    student = StudentProfile.query.get(student_profile_id)
    if not student:
        return f"Student {student_profile_id} not found."
    
    # Query all applications
    apps = Application.query.filter_by(student_id=student_profile_id).all()
    
    # Prepare directory
    os.makedirs("static/exports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"student_{student_profile_id}_{timestamp}.csv"
    filepath = os.path.join("static/exports", filename)
    
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Application ID", "Company Name", "Job Title", "Job Type", 
            "CTC (LPA)", "Applied Date", "Status", "Recruiter Remarks", "Rejection Reason"
        ])
        
        for app in apps:
            drive = app.drive
            writer.writerow([
                app.id,
                drive.company.company_name if drive.company else "Unknown",
                drive.job_title,
                drive.job_type,
                float(drive.ctc_lpa),
                app.applied_at.isoformat(),
                app.status,
                app.company_remarks or "",
                app.rejection_reason or ""
            ])
            
    # Send an in-app notification with HTML link
    link = f"/static/exports/{filename}"
    notif = Notification(
        user_id=user_id,
        title="CSV Export Completed",
        message=f'Your applications history export is ready. <a href="{link}" download target="_blank" class="text-primary fw-bold text-decoration-none">Download CSV</a>',
        type="system"
    )
    db.session.add(notif)
    db.session.commit()
    
    return f"Export completed for student {student_profile_id} -> {filename}"


# -------------------------------------------------------------
# 2. Export Company Placements Task
# -------------------------------------------------------------
@celery_app.task(name="tasks.export_company_placements")
def export_company_placements(company_profile_id, user_id):
    company = CompanyProfile.query.get(company_profile_id)
    if not company:
        return f"Company {company_profile_id} not found."
        
    # Get all applications for this company's drives
    drives = PlacementDrive.query.filter_by(company_id=company_profile_id).all()
    drive_ids = [d.id for d in drives]
    
    apps = Application.query.filter(Application.drive_id.in_(drive_ids)).all() if drive_ids else []
    
    # Prepare directory
    os.makedirs("static/exports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"company_{company_profile_id}_{timestamp}.csv"
    filepath = os.path.join("static/exports", filename)
    
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Application ID", "Student Name", "Roll Number", "Branch", "CGPA", 
            "Job Title", "Applied Date", "Current Status", "Offer CTC", 
            "Designation", "Location", "Offer Status"
        ])
        
        for app in apps:
            student = app.student
            offer = app.offer
            writer.writerow([
                app.id,
                student.full_name,
                student.roll_number,
                student.branch,
                float(student.cgpa),
                app.drive.job_title,
                app.applied_at.isoformat(),
                app.status,
                float(offer.ctc_lpa) if offer else "",
                offer.designation if offer else "",
                offer.location if offer else "",
                offer.status if offer else "No Offer"
            ])
            
    # Send notification
    link = f"/static/exports/{filename}"
    notif = Notification(
        user_id=user_id,
        title="Placement Export Completed",
        message=f'Your placement history export is ready. <a href="{link}" download target="_blank" class="text-primary fw-bold text-decoration-none">Download CSV</a>',
        type="system"
    )
    db.session.add(notif)
    db.session.commit()
    
    return f"Export completed for company {company_profile_id} -> {filename}"


# -------------------------------------------------------------
# 3. Generate Placement Analytics & Reports Task
# -------------------------------------------------------------
@celery_app.task(name="tasks.generate_monthly_report")
def generate_monthly_report(company_profile_id, user_id):
    company = CompanyProfile.query.get(company_profile_id)
    if not company:
        return f"Company {company_profile_id} not found."
        
    drives = PlacementDrive.query.filter_by(company_id=company_profile_id).all()
    drive_ids = [d.id for d in drives]
    
    apps = Application.query.filter(Application.drive_id.in_(drive_ids)).all() if drive_ids else []
    offers = Offer.query.filter(Offer.drive_id.in_(drive_ids)).all() if drive_ids else []
    
    # Calculate stats
    total_drives = len(drives)
    total_apps = len(apps)
    
    status_counts = {
        "applied": 0, "shortlisted": 0, "interviewing": 0, "selected": 0, "rejected": 0
    }
    for app in apps:
        if app.status in status_counts:
            status_counts[app.status] += 1
            
    placements = [o for o in offers if o.status in ["accepted", "issued"]]
    total_placements = len(placements)
    
    avg_ctc = 0
    if placements:
        avg_ctc = sum(float(o.ctc_lpa) for o in placements) / total_placements
        
    placed_students = []
    for o in placements:
        placed_students.append({
            "name": o.student.full_name,
            "roll": o.student.roll_number,
            "branch": o.student.branch,
            "cgpa": float(o.student.cgpa),
            "designation": o.designation,
            "ctc": float(o.ctc_lpa)
        })
        
    # Build Directories
    os.makedirs("static/reports", exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. HTML Report
    html_filename = f"report_company_{company_profile_id}_{timestamp}.html"
    html_filepath = os.path.join("static/reports", html_filename)
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Placement Report - {company.company_name}</title>
    <style>
        body {{ font-family: 'Outfit', 'Helvetica Neue', Arial, sans-serif; color: #333; margin: 0; padding: 40px; background-color: #f8fafc; }}
        .container {{ max-width: 900px; margin: 0 auto; background: #ffffff; padding: 40px; border-radius: 12px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }}
        .header {{ border-bottom: 2px solid #e2e8f0; padding-bottom: 20px; margin-bottom: 30px; }}
        .header h1 {{ margin: 0; color: #1e3a8a; font-size: 28px; }}
        .header p {{ margin: 5px 0 0 0; color: #64748b; font-size: 14px; }}
        .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-bottom: 40px; }}
        .card {{ background: #f1f5f9; padding: 20px; border-radius: 8px; text-align: center; border: 1px solid #e2e8f0; }}
        .card .value {{ font-size: 24px; font-weight: bold; color: #0f172a; margin-bottom: 5px; }}
        .card .label {{ font-size: 12px; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; }}
        h2 {{ color: #1e293b; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-bottom: 20px; font-size: 20px; }}
        table {{ wsl-width: 100%; border-collapse: collapse; margin-bottom: 30px; }}
        th, td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #e2e8f0; }}
        th {{ bg-color: #f8fafc; color: #475569; font-weight: 600; }}
        tr:hover td {{ bg-color: #f8fafc; }}
        .badge {{ display: inline-block; padding: 3px 8px; font-size: 11px; font-weight: bold; border-radius: 4px; text-transform: uppercase; }}
        .badge-success {{ background-color: #dcfce7; color: #15803d; }}
        .footer {{ text-align: center; margin-top: 50px; font-size: 12px; color: #94a3b8; border-top: 1px solid #e2e8f0; padding-top: 20px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Placement Analytics Report</h1>
            <p>Generated for <strong>{company.company_name}</strong> on {datetime.now().strftime('%B %d, %Y')}</p>
        </div>
        
        <div class="grid">
            <div class="card">
                <div class="value">{total_drives}</div>
                <div class="label">Total Drives</div>
            </div>
            <div class="card">
                <div class="value">{total_apps}</div>
                <div class="label">Applications</div>
            </div>
            <div class="card">
                <div class="value">{total_placements}</div>
                <div class="label">Placements</div>
            </div>
            <div class="card">
                <div class="value">{avg_ctc:.2f} LPA</div>
                <div class="label">Avg CTC Offered</div>
            </div>
        </div>
        
        <h2>Application Funnel breakdown</h2>
        <table style="width: 100%;">
            <thead>
                <tr>
                    <th>Status Stage</th>
                    <th>Count</th>
                    <th>Percentage</th>
                </tr>
            </thead>
            <tbody>
                <tr><td>Applied / Initial</td><td>{status_counts['applied']}</td><td>{(status_counts['applied']/total_apps*100 if total_apps else 0):.1f}%</td></tr>
                <tr><td>Shortlisted</td><td>{status_counts['shortlisted']}</td><td>{(status_counts['shortlisted']/total_apps*100 if total_apps else 0):.1f}%</td></tr>
                <tr><td>Interviewing</td><td>{status_counts['interviewing']}</td><td>{(status_counts['interviewing']/total_apps*100 if total_apps else 0):.1f}%</td></tr>
                <tr><td>Selected</td><td>{status_counts['selected']}</td><td>{(status_counts['selected']/total_apps*100 if total_apps else 0):.1f}%</td></tr>
                <tr><td>Rejected</td><td>{status_counts['rejected']}</td><td>{(status_counts['rejected']/total_apps*100 if total_apps else 0):.1f}%</td></tr>
            </tbody>
        </table>
        
        <h2>Placed Candidates List</h2>
        {f'<p style="color: #64748b; font-style: italic;">No placements recorded yet.</p>' if not placed_students else ''}
        {'''
        <table style="width: 100%;">
            <thead>
                <tr>
                    <th>Student Name</th>
                    <th>Roll Number</th>
                    <th>Branch</th>
                    <th>CGPA</th>
                    <th>Designation</th>
                    <th>CTC (LPA)</th>
                </tr>
            </thead>
            <tbody>
        ''' if placed_students else ''}
        {
            "".join([f"""
                <tr>
                    <td><strong>{ps['name']}</strong></td>
                    <td>{ps['roll']}</td>
                    <td>{ps['branch']}</td>
                    <td>{ps['cgpa']:.2f}</td>
                    <td>{ps['designation']}</td>
                    <td><span class="badge badge-success">{ps['ctc']:.2f} LPA</span></td>
                </tr>
            """ for ps in placed_students]) if placed_students else ""
        }
        {'''
            </tbody>
        </table>
        ''' if placed_students else ''}
        
        <div class="footer">
            CampusHire Placement Portal &copy; {datetime.now().year} &bull; Confidential Analytical Document
        </div>
    </div>
</body>
</html>
"""
    with open(html_filepath, "w", encoding="utf-8") as hf:
        hf.write(html_content)
        
    # 2. PDF Report using ReportLab
    pdf_filename = f"report_company_{company_profile_id}_{timestamp}.pdf"
    pdf_filepath = os.path.join("static/reports", pdf_filename)
    
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        
        doc = SimpleDocTemplate(pdf_filepath, pagesize=letter,
                                rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        story = []
        styles = getSampleStyleSheet()
        
        # Styles
        title_style = ParagraphStyle(
            name="TitleStyle",
            parent=styles["Heading1"],
            fontSize=24,
            textColor=colors.HexColor("#1e3a8a"),
            spaceAfter=15
        )
        subtitle_style = ParagraphStyle(
            name="SubTitleStyle",
            parent=styles["Normal"],
            fontSize=11,
            textColor=colors.HexColor("#64748b"),
            spaceAfter=30
        )
        h2_style = ParagraphStyle(
            name="H2Style",
            parent=styles["Heading2"],
            fontSize=16,
            textColor=colors.HexColor("#1e293b"),
            spaceBefore=15,
            spaceAfter=15
        )
        cell_style = ParagraphStyle(
            name="CellStyle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#334155")
        )
        header_cell_style = ParagraphStyle(
            name="HeaderCellStyle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.white,
            fontWeight="bold"
        )
        
        # Title
        story.append(Paragraph("Placement Analytics Report", title_style))
        story.append(Paragraph(f"Generated for <b>{company.company_name}</b> on {datetime.now().strftime('%B %d, %Y')}", subtitle_style))
        story.append(Spacer(1, 10))
        
        # Grid/Metrics Table
        metric_data = [
            [
                Paragraph("<b>Total Drives</b>", cell_style),
                Paragraph("<b>Applications</b>", cell_style),
                Paragraph("<b>Placements</b>", cell_style),
                Paragraph("<b>Avg CTC</b>", cell_style)
            ],
            [
                Paragraph(str(total_drives), h2_style),
                Paragraph(str(total_apps), h2_style),
                Paragraph(str(total_placements), h2_style),
                Paragraph(f"{avg_ctc:.2f} LPA", h2_style)
            ]
        ]
        metric_table = Table(metric_data, colWidths=[130, 130, 130, 130])
        metric_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f1f5f9")),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#e2e8f0")),
            ('TOPPADDING', (0,0), (-1,-1), 12),
            ('BOTTOMPADDING', (0,0), (-1,-1), 12),
        ]))
        story.append(metric_table)
        story.append(Spacer(1, 25))
        
        # Funnel Breakdowns
        story.append(Paragraph("Application Funnel Breakdown", h2_style))
        funnel_data = [
            [Paragraph("<b>Status Stage</b>", header_cell_style), Paragraph("<b>Count</b>", header_cell_style), Paragraph("<b>Percentage</b>", header_cell_style)],
            [Paragraph("Applied", cell_style), Paragraph(str(status_counts['applied']), cell_style), Paragraph(f"{(status_counts['applied']/total_apps*100 if total_apps else 0):.1f}%", cell_style)],
            [Paragraph("Shortlisted", cell_style), Paragraph(str(status_counts['shortlisted']), cell_style), Paragraph(f"{(status_counts['shortlisted']/total_apps*100 if total_apps else 0):.1f}%", cell_style)],
            [Paragraph("Interviewing", cell_style), Paragraph(str(status_counts['interviewing']), cell_style), Paragraph(f"{(status_counts['interviewing']/total_apps*100 if total_apps else 0):.1f}%", cell_style)],
            [Paragraph("Selected", cell_style), Paragraph(str(status_counts['selected']), cell_style), Paragraph(f"{(status_counts['selected']/total_apps*100 if total_apps else 0):.1f}%", cell_style)],
            [Paragraph("Rejected", cell_style), Paragraph(str(status_counts['rejected']), cell_style), Paragraph(f"{(status_counts['rejected']/total_apps*100 if total_apps else 0):.1f}%", cell_style)]
        ]
        funnel_table = Table(funnel_data, colWidths=[200, 150, 170])
        funnel_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e3a8a")),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(funnel_table)
        story.append(Spacer(1, 25))
        
        # Placed candidates List
        story.append(Paragraph("Placed Candidates List", h2_style))
        if not placed_students:
            story.append(Paragraph("No placements recorded yet.", cell_style))
        else:
            placed_data = [
                [
                    Paragraph("<b>Student Name</b>", header_cell_style),
                    Paragraph("<b>Roll Number</b>", header_cell_style),
                    Paragraph("<b>Branch</b>", header_cell_style),
                    Paragraph("<b>CGPA</b>", header_cell_style),
                    Paragraph("<b>Designation</b>", header_cell_style),
                    Paragraph("<b>CTC (LPA)</b>", header_cell_style)
                ]
            ]
            for ps in placed_students:
                placed_data.append([
                    Paragraph(f"<b>{ps['name']}</b>", cell_style),
                    Paragraph(ps['roll'], cell_style),
                    Paragraph(ps['branch'], cell_style),
                    Paragraph(f"{ps['cgpa']:.2f}", cell_style),
                    Paragraph(ps['designation'], cell_style),
                    Paragraph(f"{ps['ctc']:.2f} LPA", cell_style)
                ])
                
            placed_table = Table(placed_data, colWidths=[120, 80, 80, 50, 110, 80])
            placed_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e3a8a")),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
                ('TOPPADDING', (0,0), (-1,-1), 8),
                ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ]))
            story.append(placed_table)
            
        doc.build(story)
    except Exception as pdf_err:
        print(f"PDF creation failed: {pdf_err}")
        # Even if PDF generation fails, we still have the HTML report.
        pdf_filename = None
        
    # Send Notification
    html_link = f"/static/reports/{html_filename}"
    pdf_link = f"/static/reports/{pdf_filename}" if pdf_filename else None
    
    if pdf_link:
        message = f'Monthly placement analytics report generated. <a href="{html_link}" target="_blank" class="text-primary fw-bold text-decoration-none">View HTML Report</a> | <a href="{pdf_link}" download target="_blank" class="text-primary fw-bold text-decoration-none">Download PDF Report</a>'
    else:
        message = f'Monthly placement analytics report generated. <a href="{html_link}" target="_blank" class="text-primary fw-bold text-decoration-none">View HTML Report</a>'
        
    notif = Notification(
        user_id=user_id,
        title="Placement Analytics Report Ready",
        message=message,
        type="system"
    )
    db.session.add(notif)
    db.session.commit()
    
    return f"Report generated for company {company_profile_id}"


# -------------------------------------------------------------
# 4. Celery Beat Task: Send Interview Reminders
# -------------------------------------------------------------
@celery_app.task(name="tasks.send_interview_reminders")
def send_interview_reminders():
    # Find interviews scheduled in the next 24 hours
    now = datetime.utcnow()
    tomorrow = now + timedelta(days=1)
    
    interviews = Interview.query.filter(
        Interview.scheduled_at >= now,
        Interview.scheduled_at <= tomorrow,
        Interview.result == "pending"
    ).all()
    
    log_dir = "static"
    os.makedirs(log_dir, exist_ok=True)
    log_filepath = os.path.join(log_dir, "reminders.log")
    
    reminders_sent = 0
    with open(log_filepath, mode="a", encoding="utf-8") as log_file:
        for iv in interviews:
            app = iv.application
            student = app.student
            student_user = student.user
            drive = app.drive
            company_name = drive.company.company_name if drive.company else "Unknown"
            
            # 1. Log simulation reminder (Email/SMS/GChat)
            log_line = (
                f"[{datetime.now().isoformat()}] Reminder Sent to Student Email: '{student_user.email}' "
                f"| SMS/Phone: '{student.phone or 'N/A'}' | GChat Hook: 'https://chat.googleapis.com/...'\n"
                f"   - Message: Hi {student.full_name}, you have a scheduled interview for the role '{drive.job_title}' "
                f"at {company_name} (Round {iv.round_number}: {iv.round_name}) on {iv.scheduled_at.isoformat()} ({iv.mode}). "
                f"Location/Link: {iv.location_or_link}.\n"
            )
            log_file.write(log_line)
            
            # 2. Add in-app notification
            notif_message = (
                f"Reminder: Your interview for '{drive.job_title}' (Round {iv.round_number}: {iv.round_name}) "
                f"with {company_name} is scheduled at {iv.scheduled_at.strftime('%Y-%m-%d %H:%M')} ({iv.mode}). "
                f"Join details: {iv.location_or_link}."
            )
            
            # Avoid sending duplicate reminders for the same interview
            existing_notif = Notification.query.filter_by(
                user_id=student_user.id,
                ref_id=iv.id,
                title="Upcoming Interview Reminder"
            ).first()
            
            if not existing_notif:
                notif = Notification(
                    user_id=student_user.id,
                    title="Upcoming Interview Reminder",
                    message=notif_message,
                    type="application",
                    ref_id=iv.id
                )
                db.session.add(notif)
                reminders_sent += 1
                
        if reminders_sent > 0:
            db.session.commit()
            
    return f"Sent {reminders_sent} interview reminders."


# -------------------------------------------------------------
# 5. Celery Beat Task: Generate all monthly reports
# -------------------------------------------------------------
@celery_app.task(name="tasks.generate_all_monthly_reports")
def generate_all_monthly_reports():
    companies = CompanyProfile.query.filter_by(approval_status="approved").all()
    count = 0
    for company in companies:
        generate_monthly_report.delay(company.id, company.user_id)
        count += 1
    return f"Triggered monthly reports for {count} approved companies."
