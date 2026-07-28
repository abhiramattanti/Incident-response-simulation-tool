// Global JavaScript Utilities for Cyber IR Simulation Tool

function showToast(message, category = 'info') {
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) return;

    const colors = {
        'success': 'border-emerald-500 bg-emerald-950/90 text-emerald-300',
        'danger': 'border-rose-500 bg-rose-950/90 text-rose-300',
        'warning': 'border-amber-500 bg-amber-950/90 text-amber-300',
        'info': 'border-cyan-500 bg-cyan-950/90 text-cyan-300'
    };

    const icons = {
        'success': 'fa-circle-check',
        'danger': 'fa-triangle-exclamation',
        'warning': 'fa-bell',
        'info': 'fa-circle-info'
    };

    const toast = document.createElement('div');
    toast.className = `flex items-center gap-3 px-4 py-3 border rounded-lg shadow-xl backdrop-blur-md transition-all transform translate-y-2 opacity-0 ${colors[category] || colors['info']}`;
    toast.innerHTML = `
        <i class="fa-solid ${icons[category] || icons['info']} text-lg"></i>
        <div class="flex-1 text-sm font-medium">${message}</div>
        <button onclick="this.parentElement.remove()" class="text-gray-400 hover:text-white">
            <i class="fa-solid fa-xmark"></i>
        </button>
    `;

    toastContainer.appendChild(toast);

    setTimeout(() => {
        toast.classList.remove('translate-y-2', 'opacity-0');
    }, 10);

    setTimeout(() => {
        toast.classList.add('opacity-0', '-translate-y-2');
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Global modal toggler
function toggleModal(modalId, show = true) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    if (show) {
        modal.classList.remove('hidden');
        modal.classList.add('flex');
    } else {
        modal.classList.add('hidden');
        modal.classList.remove('flex');
    }
}
