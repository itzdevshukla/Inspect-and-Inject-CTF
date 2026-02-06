console.log('Nexus ERP Dashboard v2.0.1 loaded');
console.log('Connecting to analytics stream...');

document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', () => {
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        item.classList.add('active');
    });
});
