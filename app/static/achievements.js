document.addEventListener('DOMContentLoaded', () => {
    const generateBtn = document.getElementById('generate-achievements-btn');
    if (!generateBtn) return;

    const renderList = (elementId, items, emptyText) => {
        const ul = document.getElementById(elementId);
        if (!items || items.length === 0) {
            ul.innerHTML = `<li class="empty-msg">${emptyText}</li>`;
            return;
        }
        ul.innerHTML = items.map(text => `<li>${text}</li>`).join('');
    };

    generateBtn.addEventListener('click', async () => {
        try {
            const response = await fetch('/api/achievements/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });

            if (!response.ok) {
                const err = await response.json();
                alert(err.detail || 'Ошибка при формировании достижений');
                return;
            }

            const data = await response.json();

            renderList('top-hours-list', data.top_hours, 'Нет сотрудников, выполнивших норму часов');
            renderList('low-hours-list', data.low_hours, 'Все сотрудники отработали норму');
            renderList('top-sales-list', data.top_sales, 'Нет сотрудников с выполнением плана ≥ 100%');
            renderList('low-sales-list', data.low_sales, 'Все сотрудники выполнили план продаж');
            renderList('hr-changes-list', data.hr_changes, 'Кадровых изменений по итогам периода нет');

            document.getElementById('achievements-wrapper').style.display = 'block';
        } catch (error) {
            console.error('Ошибка сети:', error);
            alert('Не удалось связаться с сервером.');
        }
    });
});
