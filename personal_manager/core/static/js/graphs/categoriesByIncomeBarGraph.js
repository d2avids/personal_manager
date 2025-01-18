document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard for Project Earnings/Expenses initialized');

    function fetchProjectChartData(groupBy = 'month', startDate = '', endDate = '') {
        // Get the project canvas and the API endpoint
        const projectCanvas = document.getElementById("categoriesByIncomeBarGraph");
        const cardBody = projectCanvas.closest('.card-body[data-api-endpoint]');
        const apiEndpoint = cardBody ? cardBody.dataset.apiEndpoint : null;

        if (!apiEndpoint) {
            console.error("API endpoint not found in data-api-endpoint attribute.");
            return;
        }

        // Build query parameters for the API request
        const params = new URLSearchParams({ groupBy, startDate, endDate });

        fetch(`${apiEndpoint}?${params.toString()}`)
            .then(response => {
                if (!response.ok) throw new Error(`HTTP error: ${response.status}`);
                return response.json();
            })
            .then(data => {
                if (!data.labels || !data.data || !data.currency_symbol) {
                    throw new Error("API response is missing required fields: labels, data, or currency_symbol.");
                }
                renderCategoriesByIncomeBarGraph(projectCanvas, data.labels, data.data, data.currency_symbol);
            })
            .catch(error => console.error('Error fetching project chart data:', error));
    }

    function renderCategoriesByIncomeBarGraph(canvas, labels, data, currency) {
        const ctx = canvas.getContext('2d');
        if (window.newCategoriesByIncomeBarGraph) {
            window.newCategoriesByIncomeBarGraph.destroy();
        }

        window.newCategoriesByIncomeBarGraph = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: "Earnings/Expenses",
                    backgroundColor: "#4e73df",
                    hoverBackgroundColor: "#2e59d9",
                    borderColor: "#4e73df",
                    data: data,
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: {
                    padding: {
                        left: 10,
                        right: 25,
                        top: 25,
                        bottom: 0
                    }
                },
                scales: {
                    xAxes: [{
                        time: {
                            unit: 'project'
                        },
                        gridLines: {
                            display: false,
                            drawBorder: false
                        },
                        ticks: {
                            maxTicksLimit: 10
                        },
                        maxBarThickness: 25,
                    }],
                    yAxes: [{
                        ticks: {
                            min: 0,
                            maxTicksLimit: 5,
                            padding: 10,
                            // Include a currency symbol in the ticks
                            callback: function (value) {
                                return `${currency} ${number_format(value)}`;
                            }
                        },
                        gridLines: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2]
                        }
                    }],
                },
                legend: {
                    display: false
                },
                tooltips: {
                    titleMarginBottom: 10,
                    titleFontColor: '#6e707e',
                    titleFontSize: 14,
                    backgroundColor: "rgb(255,255,255)",
                    bodyFontColor: "#858796",
                    borderColor: '#dddfeb',
                    borderWidth: 1,
                    xPadding: 15,
                    yPadding: 15,
                    displayColors: false,
                    caretPadding: 10,
                    callbacks: {
                        label: function (tooltipItem, chart) {
                            const datasetLabel = chart.datasets[tooltipItem.datasetIndex].label || '';
                            return `${datasetLabel}: ${currency} ${number_format(tooltipItem.yLabel)}`.replace(/:\s?/, ': ');
                        }
                    }
                },
            }
        });
    }

    // Apply filters when the "Apply Filters" button is clicked
    document.getElementById('applyFilters').addEventListener('click', () => {
        const groupBy = document.getElementById('grouping').value;
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;

        fetchProjectChartData(groupBy, startDate, endDate);
    });

    // Initial load
    fetchProjectChartData();
});
