let recommendationChart = null;

document.addEventListener('DOMContentLoaded', () => {
    const countrySelect = document.getElementById('country-select');
    const monthSelect = document.getElementById('month-select');
    const searchBtn = document.getElementById('search-btn');
    const productContainer = document.getElementById('product-container');
    const loading = document.getElementById('loading');
    const noResults = document.getElementById('no-results');
    const chartWrapper = document.getElementById('chart-wrapper');

    // Fetch KPIs
    fetch('/api/stats')
        .then(res => res.json())
        .then(data => {
            animateValue("kpi-tx", 0, data.transactions, 1500);
            animateValue("kpi-items", 0, data.unique_items, 1500);
            animateValue("kpi-countries", 0, data.countries, 1500);
        });

    fetch('/api/countries')
        .then(res => res.json())
        .then(data => {
            data.countries.forEach(country => {
                // Ensure United Kingdom is first/default after Global
                const opt = document.createElement('option');
                opt.value = country;
                opt.textContent = country;
                countrySelect.appendChild(opt);
            });
        });

    fetchRecommendations('All', 0);

    searchBtn.addEventListener('click', () => {
        searchBtn.innerHTML = "Processing Data...";
        searchBtn.style.opacity = "0.7";
        setTimeout(() => {
            fetchRecommendations(countrySelect.value, monthSelect.value);
            searchBtn.innerHTML = "Initialize Modelling";
            searchBtn.style.opacity = "1";
        }, 500);
    });

    function fetchRecommendations(country, month) {
        productContainer.innerHTML = '';
        noResults.classList.add('hidden');
        chartWrapper.classList.add('hidden');
        loading.classList.remove('hidden');

        let url = '/api/recommend?';
        if (country !== 'All') url += `country=${encodeURIComponent(country)}&`;
        if (month != 0) url += `month=${month}`;

        fetch(url)
            .then(res => res.json())
            .then(data => {
                loading.classList.add('hidden');
                const items = data.data;
                if (!items || items.length === 0) {
                    noResults.classList.remove('hidden');
                } else {
                    renderChart(items);
                    chartWrapper.classList.remove('hidden');
                    renderCards(items);
                }
            })
            .catch(err => {
                loading.classList.add('hidden');
                console.error("Error:", err);
            });
    }

    function renderCards(items) {
        items.forEach((item, index) => {
            const card = document.createElement('div');
            card.className = 'card';
            card.innerHTML = `
                <div class="card-title">${item.name}</div>
                <div class="card-quantity">${item.value.toLocaleString()} units modelled</div>
            `;
            productContainer.appendChild(card);
            
            // Staggered animation
            setTimeout(() => {
                card.classList.add('appear');
            }, 100 * index);
        });
    }

    function renderChart(items) {
        const ctx = document.getElementById('recommendationChart').getContext('2d');
        const labels = items.map(i => i.name.length > 25 ? i.name.substring(0, 25) + '...' : i.name);
        const dataVals = items.map(i => i.value);

        if (recommendationChart) {
            recommendationChart.destroy();
        }

        Chart.defaults.color = '#90a0be';
        Chart.defaults.font.family = "'Inter', sans-serif";

        recommendationChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Units Modelled',
                    data: dataVals,
                    backgroundColor: getGradient(ctx),
                    borderRadius: 8,
                    borderSkipped: false,
                    barPercentage: 0.6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: 'rgba(16, 21, 34, 0.95)',
                        titleFont: { family: "'Outfit', sans-serif", size: 14 },
                        padding: 12,
                        cornerRadius: 8,
                        borderColor: 'rgba(0, 240, 255, 0.4)',
                        borderWidth: 1
                    }
                },
                scales: {
                    x: { grid: { color: 'rgba(255,255,255,0.05)' }, border: { display: false } },
                    y: { grid: { display: false }, border: { display: false } }
                },
                animation: {
                    duration: 1500,
                    easing: 'easeOutQuart'
                }
            }
        });
    }

    function getGradient(ctx) {
        const gradient = ctx.createLinearGradient(0, 0, 800, 0);
        gradient.addColorStop(0, 'rgba(0, 136, 255, 0.8)');
        gradient.addColorStop(1, 'rgba(0, 240, 255, 0.8)');
        return gradient;
    }

    function animateValue(id, start, end, duration) {
        const obj = document.getElementById(id);
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start).toLocaleString() + (id === "kpi-tx" ? "+" : "");
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }
});
