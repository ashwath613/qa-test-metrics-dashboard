from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import io
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)


def clean_data(df):
    df.columns = df.columns.str.strip()

    required = ["TestCase_ID","Module","Status","Execution_Time","Defect_Count"]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"{col} column missing")

    df["Status"] = df["Status"].astype(str).str.strip().str.capitalize()
    df = df[df["Status"].isin(["Pass","Fail"])]

    df["Execution_Time"] = pd.to_numeric(df["Execution_Time"], errors="coerce").fillna(0)
    df["Defect_Count"] = pd.to_numeric(df["Defect_Count"], errors="coerce").fillna(0)

    df["Module"] = df["Module"].fillna("Unknown")

    return df


def calculate_metrics(df):
    total = len(df)
    passed = len(df[df["Status"]=="Pass"])
    failed = len(df[df["Status"]=="Fail"])

    pass_rate = (passed/total)*100 if total else 0
    fail_rate = (failed/total)*100 if total else 0

    defects = df["Defect_Count"].sum()
    defect_density = defects/total if total else 0

    total_time = df["Execution_Time"].sum()
    efficiency = total/(total_time/3600) if total_time else 0

    module_pass = (
        df.groupby("Module")["Status"]
        .apply(lambda x:(x=="Pass").mean()*100)
        .round(2)
        .to_dict()
    )

    module_defects = df.groupby("Module")["Defect_Count"].sum().to_dict()

    insights = []

    if pass_rate > 90:
        insights.append("Most tests are passing. Build looks stable.")
    elif pass_rate > 70:
        insights.append("Pass rate is decent but not fully stable yet.")
    else:
        insights.append("Too many failures in this run. Needs attention.")

    if defect_density > 0.5:
        insights.append("Defects per test case are on the higher side.")
    else:
        insights.append("Defect count looks under control.")

    if efficiency < 50:
        insights.append("Execution speed is slow. Parallel runs might help.")
    else:
        insights.append("Execution speed looks fine.")

    weak = [m for m,v in module_pass.items() if v<70]
    if weak:
        insights.append("Modules needing attention: " + ", ".join(weak))

    return {
        "summary":{
            "total_tests":total,
            "pass_rate":round(pass_rate,2),
            "fail_rate":round(fail_rate,2),
            "defect_density":round(defect_density,2),
            "efficiency":round(efficiency,2)
        },
        "charts":{
            "pass":passed,
            "fail":failed,
            "module_pass":module_pass,
            "module_defects":module_defects
        },
        "insights":insights
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    file = request.files.get("file")

    if not file:
        return jsonify({"error":"No file uploaded"})

    df = pd.read_csv(file)
    df = clean_data(df)
    metrics = calculate_metrics(df)

    return jsonify(metrics)


@app.route("/download-csv", methods=["POST"])
def download_csv():
    file = request.files.get("file")

    df = pd.read_csv(file)
    df = clean_data(df)
    metrics = calculate_metrics(df)

    summary = pd.DataFrame([metrics["summary"]])

    output = io.StringIO()
    summary.to_csv(output, index=False)
    output.seek(0)

    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="test_metrics_report.csv"
    )


@app.route("/download-pdf", methods=["POST"])
def download_pdf():
    file = request.files.get("file")

    df = pd.read_csv(file)
    df = clean_data(df)
    metrics = calculate_metrics(df)

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)

    y = 800
    p.setFont("Helvetica-Bold",16)
    p.drawString(50,y,"QA Test Metrics Report")
    y -= 40

    p.setFont("Helvetica",12)
    for k,v in metrics["summary"].items():
        p.drawString(50,y,f"{k.replace('_',' ').title()}: {v}")
        y -= 20

    y -= 20
    p.drawString(50,y,"Insights:")
    y -= 20

    for ins in metrics["insights"]:
        p.drawString(60,y,"- "+ins)
        y -= 18

    p.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="test_metrics_report.pdf",
        mimetype="application/pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)
