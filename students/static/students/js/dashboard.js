(() => {
    const readChartData = (id) => {
        const element = document.getElementById(id);
        return element ? JSON.parse(element.textContent) : [];
    };

    const studentlyRed = '#c91624';
    const studentlyBlack = '#262626';
    const chartColors = [studentlyRed, studentlyBlack, '#777777', '#df5b64', '#aaaaaa'];

    const subjectCanvas = document.getElementById('subjectAverageChart');
    if (subjectCanvas && window.Chart) {
        const subjects = readChartData('subject-chart-data');
        new Chart(subjectCanvas, {
            type: 'bar',
            data: {
                labels: subjects.map((item) => item.label),
                datasets: [{
                    label: 'Average marks',
                    data: subjects.map((item) => item.value),
                    backgroundColor: studentlyRed,
                    borderRadius: 5,
                    borderSkipped: false,
                    maxBarThickness: 26,
                }],
            },
            options: {
                indexAxis: 'y',
                maintainAspectRatio: false,
                responsive: true,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (context) => ` ${context.parsed.x ?? 'No marks'} / 100`,
                        },
                    },
                },
                scales: {
                    x: {
                        beginAtZero: true,
                        max: 100,
                        grid: { color: '#eeeeee' },
                        ticks: { stepSize: 20 },
                    },
                    y: {
                        grid: { display: false },
                    },
                },
            },
        });
    }

    const departmentCanvas = document.getElementById('departmentChart');
    if (departmentCanvas && window.Chart) {
        const departments = readChartData('department-chart-data');
        new Chart(departmentCanvas, {
            type: 'doughnut',
            data: {
                labels: departments.map((item) => item.label),
                datasets: [{
                    data: departments.map((item) => item.value),
                    backgroundColor: chartColors,
                    borderColor: '#ffffff',
                    borderWidth: 3,
                    hoverOffset: 5,
                }],
            },
            options: {
                maintainAspectRatio: false,
                responsive: true,
                cutout: '66%',
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: {
                            color: studentlyBlack,
                            boxWidth: 10,
                            usePointStyle: true,
                        },
                    },
                },
            },
        });
    }
})();
