let pieChart, modulePassChart, moduleDefectChart;

function upload() {
    let file = document.getElementById("fileInput").files[0];
    let formData = new FormData();
    formData.append("file", file);

    fetch("/upload", {
        method: "POST",
        body: formData
    })
    .then(res => res.json())
    .then(data => render(data));
}

function render(data) {
    if (data.error) {
        alert(data.error);
        return;
    }

    document.getElementById("total").innerText = data.summary.total_tests;
    document.getElementById("passRate").innerText = data.summary.pass_rate + "%";
    document.getElementById("failRate").innerText = data.summary.fail_rate + "%";
    document.getElementById("defectDensity").innerText = data.summary.defect_density;
    document.getElementById("efficiency").innerText = data.summary.efficiency;

    if (pieChart) pieChart.destroy();
    pieChart = new Chart(document.getElementById("pieChart"), {
        type: "pie",
        data: {
            labels: ["Pass", "Fail"],
            datasets: [{
                data: [data.charts.pass, data.charts.fail]
            }]
        }
    });

    if (modulePassChart) modulePassChart.destroy();
    modulePassChart = new Chart(document.getElementById("modulePassChart"), {
        type: "bar",
        data: {
            labels: Object.keys(data.charts.module_pass),
            datasets: [{
                label: "Pass %",
                data: Object.values(data.charts.module_pass)
            }]
        }
    });

    if (moduleDefectChart) moduleDefectChart.destroy();
    moduleDefectChart = new Chart(document.getElementById("moduleDefectChart"), {
        type: "bar",
        data: {
            labels: Object.keys(data.charts.module_defects),
            datasets: [{
                label: "Defects",
                data: Object.values(data.charts.module_defects)
            }]
        }
    });

    let ul = document.getElementById("insights");
    ul.innerHTML = "";
    data.insights.forEach(i => {
        let li = document.createElement("li");
        li.innerText = i;
        ul.appendChild(li);
    });
}

function downloadCSV() {
    let file = document.getElementById("fileInput").files[0];
    let fd = new FormData();
    fd.append("file", file);

    fetch("/download-csv", { method: "POST", body: fd })
    .then(res => res.blob())
    .then(blob => {
        let a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "test_metrics_report.csv";
        a.click();
    });
}

function downloadPDF() {
    let file = document.getElementById("fileInput").files[0];
    let fd = new FormData();
    fd.append("file", file);

    fetch("/download-pdf", { method: "POST", body: fd })
    .then(res => res.blob())
    .then(blob => {
        let a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "test_metrics_report.pdf";
        a.click();
    });
}
