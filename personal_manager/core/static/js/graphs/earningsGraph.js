document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard for Earnings initialized');

    function fetchEarningsChartData(type = 'income', groupBy = 'month', startDate = '', endDate = '', currency = '') {
        const earningsCanvas = document.getElementById('earningsGraph');
        const cardBody = earningsCanvas.closest('.card-body[data-api-endpoint]');
        const apiEndpoint = cardBody ? cardBody.dataset.apiEndpoint : null;

        if (!apiEndpoint) {
            console.error('API endpoint not found for Earnings.');
            return;
        }

        const params = new URLSearchParams(
            {
                type, groupBy, startDate, endDate, currency
            }
        );

        fetch(`${apiEndpoint}?${params.toString()}`)
            .then(response => {
                if (!response.ok) throw new Error(`HTTP error: ${response.status}`);
                return response.json();
            })
            .then(data => {
                renderEarningsChart(data.labels, data.data, data.currency_symbol);
                updateEarningsStatCard(data.total, data.currency_symbol);
            })
            .catch(error => console.error('Error fetching earnings chart data:', error));
    }

    function renderEarningsChart(labels, data, currency) {
        const ctx = document.getElementById("earningsGraph");
        if (window.myEarningsChart) window.myEarningsChart.destroy();

        window.myEarningsChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: "Earnings",
                    lineTension: 0.3,
                    backgroundColor: "rgba(78, 115, 223, 0.05)",
                    borderColor: "rgba(78, 115, 223, 1)",
                    pointRadius: 3,
                    pointBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointBorderColor: "rgba(78, 115, 223, 1)",
                    pointHoverRadius: 3,
                    pointHoverBackgroundColor: "rgba(78, 115, 223, 1)",
                    pointHoverBorderColor: "rgba(78, 115, 223, 1)",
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

    function updateEarningsStatCard(totalIncome, currency) {
        window.totalIncome = totalIncome;
        document.getElementById('totalIncome').textContent = `${currency} ${number_format(totalIncome)}`.replace(/(?<=\$)\s*/, ' ');

        const netBalance = window.totalIncome - window.totalExpenses;
        document.getElementById('netBalance').textContent = `${currency} ${number_format(netBalance)}`.replace(/(?<=\$)\s*/, ' ');
    }

    document.getElementById('applyFilters').addEventListener('click', () => {
      const groupBy   = document.getElementById('grouping').value;
      const startDate = document.getElementById('startDate').value;
      const endDate   = document.getElementById('endDate').value;
      const currency  = document.getElementById('currency').value;

      fetchEarningsChartData('income', groupBy, startDate, endDate, currency);
    });

    fetchEarningsChartData();
});
