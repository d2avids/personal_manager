function getTypeFromId(id) {
    return id.toLowerCase().includes('income') ? 'income' : 'expense';
}

function generateInfiniteColors(length) {
    const colors = [];
    for (let i = 0; i < length; i++) {
        // Vary the hue to create distinct colors
        const hue = (i * 137.508) % 360; // Use the golden angle for better color distribution
        colors.push(`hsl(${hue}, 70%, 50%)`); // Saturation and lightness are fixed
    }
    return colors;
}

document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard charts initialized');

    // Chart configurations for all charts
    const chartConfigs = [
        {
            canvasId: 'projectsByIncomePieChart',
            type: 'pie',
            endpoint: 'data-api-endpoint',
            chartType: 'doughnut',
        },
        {
            canvasId: 'categoriesByIncomeBarGraph',
            type: 'bar',
            endpoint: 'data-api-endpoint',
            chartType: 'bar',
        },
        {
            canvasId: 'projectsByExpensesPieChart',
            type: 'pie',
            endpoint: 'data-api-endpoint',
            chartType: 'doughnut',
        },
        {
            canvasId: 'categoriesByExpensesBarGraph',
            type: 'bar',
            endpoint: 'data-api-endpoint',
            chartType: 'bar',
        },
    ];

    // Fetch data and render charts
    function fetchAndRenderChart(config, groupBy = 'month', startDate = '', endDate = '', currency = '') {
        const canvas = document.getElementById(config.canvasId);
        const cardBody = canvas.closest(`.card-body[${config.endpoint}]`);
        const apiEndpoint = cardBody ? cardBody.dataset.apiEndpoint : null;

        if (!apiEndpoint) {
            console.error(`API endpoint not found for canvas ${config.canvasId}`);
            return;
        }

        const params = new URLSearchParams({
            groupBy,
            startDate,
            endDate,
            type: getTypeFromId(config.canvasId),
            currency
        });
        fetch(`${apiEndpoint}?${params.toString()}`)
            .then(response => {
                if (!response.ok) throw new Error(`HTTP error: ${response.status}`);
                return response.json();
            })
            .then(data => {
                if (!data.labels || !data.data || !data.currency_symbol) {
                    throw new Error(`API response is missing required fields for ${config.canvasId}`);
                }
                renderChart(canvas, data.labels, data.data, data.currency_symbol, config.chartType);
            })
            .catch(error => console.error(`Error fetching data for chart ${config.canvasId}:`, error));
    }

    // Render chart
    function renderChart(canvas, labels, data, currency, chartType) {
        const ctx = canvas.getContext('2d');
        const existingChart = window[canvas.id];

        // Check if there's an existing chart instance
        if (existingChart instanceof Chart) {
            existingChart.destroy(); // Destroy only if it's a valid Chart instance
        }

        // Generate infinite colors for the chart
        const colors = generateInfiniteColors(data.length);

        // Create a new chart instance
        window[canvas.id] = new Chart(ctx, {
            type: chartType,
            data: {
                labels: labels,
                datasets: [{
                    data: data,
                    backgroundColor: colors, // Use generated colors
                    hoverBackgroundColor: colors.map(color => color.replace('50%', '60%')), // Slightly lighter for hover
                    borderColor: chartType === 'doughnut' ? "rgba(234, 236, 244, 1)" : "#4e73df",
                }],
            },
            options: {
                maintainAspectRatio: false,
                layout: chartType === 'bar' ? {
                    padding: {left: 10, right: 25, top: 25, bottom: 0},
                } : {},
                scales: chartType === 'bar' ? {
                    xAxes: [{
                        gridLines: {display: false, drawBorder: false},
                        ticks: {maxTicksLimit: 10},
                        maxBarThickness: 25,
                    }],
                    yAxes: [{
                        ticks: {
                            min: 0,
                            maxTicksLimit: 5,
                            padding: 10,
                            callback: function (value) {
                                return `${currency} ${number_format(value)}`;
                            },
                        },
                        gridLines: {
                            color: "rgb(234, 236, 244)",
                            zeroLineColor: "rgb(234, 236, 244)",
                            drawBorder: false,
                            borderDash: [2],
                            zeroLineBorderDash: [2],
                        },
                    }],
                } : undefined,
                legend: {
                    display: chartType === 'doughnut',
                    position: chartType === 'doughnut' ? 'bottom' : undefined,
                },
                tooltips: {
                    backgroundColor: "rgb(255,255,255)",
                    bodyFontColor: "#858796",
                    borderColor: '#dddfeb',
                    borderWidth: 1,
                    xPadding: 15,
                    yPadding: 15,
                    displayColors: false,
                    caretPadding: 10,
                    callbacks: {
                        label: function (tooltipItem, data) {
                            const dataset = data.datasets[tooltipItem.datasetIndex];
                            const label = data.labels[tooltipItem.index] || '';
                            const value = dataset.data[tooltipItem.index];
                            return `${label}: ${currency} ${number_format(value)}`.replace(/:\s?/, ': ');
                        },
                    },
                },
            },
        });
    }

    // Apply filters for all charts
    document.getElementById('applyFilters').addEventListener('click', () => {
        const groupBy = document.getElementById('grouping').value;
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;
        const currency  = document.getElementById('currency').value;

        chartConfigs.forEach(config => fetchAndRenderChart(config, groupBy, startDate, endDate, currency));
    });

    // Initial load for all charts
    chartConfigs.forEach(config => fetchAndRenderChart(config));
});
