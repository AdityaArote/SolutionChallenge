import io
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors

def generate_pdf(audit_json, session_config):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Page 1: Cover
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 80, "FairLens Bias Audit Report")
    
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 120, f"Audit ID: {audit_json.get('audit_id')}")
    c.drawString(50, height - 140, f"Timestamp: {audit_json.get('timestamp')}")
    
    fingerprint = audit_json.get("dataset_fingerprint", {})
    c.drawString(50, height - 180, f"Rows Analyzed: {fingerprint.get('row_count')}")
    c.drawString(50, height - 200, f"Schema Hash: {fingerprint.get('column_hash', '')[:16]}...")
    
    score = audit_json.get("bias_risk_score", 0)
    risk_level = audit_json.get("risk_level", "UNKNOWN")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 250, f"Bias Risk Score: {score}/100 ({risk_level})")
    
    # Simple Pass/Fail checks based on EU AI Act constraints from plan
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, height - 300, "EU AI Act Compliance Checks:")
    
    c.setFont("Helvetica", 12)
    y = height - 330
    checks = [
        ("Fairness assessment conducted", True), # we ran it
        ("Protected groups documented", len(session_config.get('protected_cols', [])) > 0),
        ("Audit trail with timestamp", True),
        ("Proxy discrimination evaluated", bool(audit_json.get("proxy_variables"))),
        ("Bias Risk Score <= 30", score <= 30)
    ]
    
    for text, passed in checks:
        status = "PASS" if passed else "FAIL"
        c.drawString(70, y, f"[{status}] {text}")
        y -= 20
        
    c.showPage()
    
    # Page 2: Metrics Summary
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, height - 80, "Metric Summary")
    y = height - 120
    
    metrics = audit_json.get("metrics", {})
    c.setFont("Helvetica", 12)
    for m_key, m_val in metrics.items():
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, str(m_key).replace("_", " ").title())
        y -= 25
        
        c.setFont("Helvetica", 12)
        for group, val in m_val.items():
            # cap text just in case per plan constraint
            text = f"  - {group[:50]}: {val}"
            c.drawString(50, y, text)
            y -= 20
            
        y -= 20

    c.save()
    buffer.seek(0)
    return buffer
