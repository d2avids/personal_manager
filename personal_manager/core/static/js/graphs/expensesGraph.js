document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard for Expenses initialized');

    function fetchExpensesChartData(type = 'expense', groupBy = 'month', startDate = '', endDate = '', currency = '') {
        const expensesCanvas = document.getElementById('expensesGraph');
        const cardBody = expensesCanvas.closest('.card-body[data-api-endpoint]');
        const apiEndpoint = cardBody ? cardBody.dataset.apiEndpoint : null;

        if (!apiEndpoint) {
            console.error('API endpoint not found for Expenses.');
            return;
        }

        const params = new URLSearchParams({type, groupBy, startDate, endDate, currency});

        fetch(`${apiEndpoint}?${params.toString()}`)
            .then(response => {
                if (!response.ok) throw new Error(`HTTP error: ${response.status}`);
                return response.json();
            })
            .then(data => {
                renderExpensesChart(data.labels, data.data, data.currency_symbol);
                updateStatCards(data.total, data.currency_symbol);
            })
            .catch(error => console.error('Error fetching expenses chart data:', error));
    }

    function renderExpensesChart(labels, data, currency) {
        const ctx = document.getElementById("expensesGraph");
        if (window.myExpensesChart) window.myExpensesChart.destroy();

        window.myExpensesChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: "Expenses",
                    lineTension: 0.3,
                    backgroundColor: "rgba(231, 74, 59, 0.05)",
                    borderColor: "rgba(231, 74, 59, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(231, 74, 59, 1)",
                    pointBorderColor: "rgba(231, 74, 59, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(231, 74, 59, 1)",
                    pointHoverBorderColor: "rgba(231, 74, 59, 1)",
                    pointHitRadius: 10,
                    pointBorderWidth: 2,
                    data: data,
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {padding: {left: 10, right: 25, top: 25, bottom: 0}},
                scales: {
                    xAxes: [{
                        time: {unit: 'date'},
                        gridLines: {display: false, drawBorder: false},
                        ticks: {maxTicksLimit: 7}
                    }],
                    yAxes: [{
                        ticks: {
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: value => `${currency} ${number_format(value)}`
                        },
                        gridLines: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    }]
                },
                legend: {display: false},
                tooltips: {
                    backgroundColor: "rgb(255,255,255)",
                    bodyFontColor: "#858796",
                    titleMarginBottom: 10,
                    titleFontColor: '#6e707e',
                    titleFontSize: 14,
                    borderColor: '#dddfeb',
                    borderWidth: 1,
                    xPadding: 15,
                    yPadding: 15,
                    displayColors: false,
                    intersect: false,
                    mode: 'index',
                    caretPadding: 10,
                    callbacks: {
                        label: (tooltipItem, chart) => {
                            const label = chart.datasets[tooltipItem.datasetIndex]?.label || '';
                            return `${label}: ${currency} ${number_format(tooltipItem.yLabel)}`.replace(/:\s?/, ': ');
                        }
                    }
                }
            }
        });
    }

    function updateStatCards(totalExpenses, currency) {
        window.totalExpenses = totalExpenses;
        document.getElementById('totalExpenses').textContent = `${currency} ${number_format(totalExpenses)}`.replace(/(?<=\$)\s*/, ' ');

        const netBalance = window.totalIncome - window.totalExpenses;
        document.getElementById('netBalance').textContent = `${currency} ${number_format(netBalance)}`.replace(/(?<=\$)\s*/, ' ');
    }

    document.getElementById('applyFilters').addEventListener('click', () => {
      const groupBy   = document.getElementById('grouping').value;
      const startDate = document.getElementById('startDate').value;
      const endDate   = document.getElementById('endDate').value;
      const currency  = document.getElementById('currency').value;

      fetchExpensesChartData('expense', groupBy, startDate, endDate, currency);
    });

    fetchExpensesChartData();
});
