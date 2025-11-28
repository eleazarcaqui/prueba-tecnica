
const API_URL = '/api/cliente.php';
const API_KEY = 'mi_clave_secreta_2025'; 

// Elementos del DOM
const searchForm = document.getElementById('searchForm');
const dniInput = document.getElementById('dni');
const searchBtn = document.getElementById('searchBtn');
const loading = document.getElementById('loading');
const errorAlert = document.getElementById('errorAlert');
const errorMessage = document.getElementById('errorMessage');
const results = document.getElementById('results');

// Event Listeners
searchForm.addEventListener('submit', handleSearch);
dniInput.addEventListener('input', handleDNIInput);


function handleDNIInput(e) {
    e.target.value = e.target.value.replace(/[^0-9]/g, '');
}

async function handleSearch(e) {
    e.preventDefault();
    
    const dni = dniInput.value.trim();
    
    // Validar DNI
    if (!dni || dni.length !== 8) {
        showError('Por favor, ingrese un DNI válido de 8 dígitos');
        return;
    }
    
    // Mostrar loading y ocultar resultados previos
    showLoading();
    hideError();
    hideResults();
    
    try {
        const data = await fetchClientData(dni);
        displayResults(data);
    } catch (error) {
        showError(error.message);
    } finally {
        hideLoading();
    }
}


async function fetchClientData(dni) {
    try {
        const response = await fetch(`${API_URL}?dni=${dni}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'API-Key': API_KEY
            }
        });
       
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.mensaje || 'Error al consultar los datos');
        }
        
        if (data.error) {
            throw new Error(data.mensaje || 'Error desconocido');
        }
        
        return data;
    } catch (error) {
        if (error.message.includes('Failed to fetch')) {
            throw new Error('No se pudo conectar con el servidor. Verifique que el contenedor esté ejecutándose.');
        }
        throw error;
    }
}

/**
 * Muestra los resultados en la interfaz
 */
function displayResults(data) {
    const { cliente, deuda, telefonos, correos } = data.data;
    
    // Información del cliente
    document.getElementById('clienteDNI').textContent = cliente.documento || 'N/A';
    document.getElementById('clienteNombres').textContent = cliente.nombres_completos || 'N/A';
    document.getElementById('clienteFecha').textContent = formatDate(cliente.fecha_nacimiento) || 'N/A';
    document.getElementById('clienteGenero').textContent = cliente.genero || 'N/A';
    document.getElementById('clienteDireccion').textContent = cliente.direccion || 'N/A';
    document.getElementById('clienteEstadoCivil').textContent = cliente.estado_civil || 'N/A';
    document.getElementById('clienteProducto').textContent = cliente.producto || 'N/A';
    
    // Deuda
    document.getElementById('deudaUSD').textContent = `$ ${formatNumber(deuda.original.monto)}`;
    
    if (deuda.tipo_cambio_disponible && deuda.soles.monto !== null) {
        document.getElementById('deudaPEN').textContent = `S/ ${formatNumber(deuda.soles.monto)}`;
        document.getElementById('tipoCambio').textContent = formatNumber(deuda.soles.tipo_cambio);
        document.getElementById('fechaTC').textContent = deuda.soles.fecha_tipo_cambio || 'N/A';
        document.getElementById('warningTC').style.display = 'none';
    } else {
        document.getElementById('deudaPEN').textContent = 'No disponible';
        document.getElementById('tipoCambio').textContent = 'N/A';
        document.getElementById('fechaTC').textContent = 'N/A';
        document.getElementById('warningTC').style.display = 'flex';
    }
    
    displayTelefonos(telefonos);
    
    displayCorreos(correos);
    
    showResults();
}


function displayTelefonos(telefonos) {
    const container = document.getElementById('telefonosList');
    const count = document.getElementById('telefonoCount');
    
    count.textContent = telefonos.length;
    container.innerHTML = '';
    
    if (telefonos.length === 0) {
        container.innerHTML = '<p style="color: var(--gray-600); text-align: center;">No hay teléfonos registrados</p>';
        return;
    }
    
    telefonos.forEach(tel => {
        const item = document.createElement('div');
        item.className = 'list-item';
        item.innerHTML = `
            <div class="list-item-content">
                <div class="list-item-icon">📱</div>
                <div class="list-item-text">
                    <div class="list-item-title">${tel.numero}</div>
                    <div class="list-item-subtitle">${tel.origen || 'Origen desconocido'} • ${tel.tipo}</div>
                </div>
            </div>
            <span class="badge badge-success">${tel.fecha_actualizacion || 'N/A'}</span>
        `;
        container.appendChild(item);
    });
}

function displayCorreos(correos) {
    const container = document.getElementById('correosList');
    const count = document.getElementById('correoCount');
    
    count.textContent = correos.length;
    container.innerHTML = '';
    
    if (correos.length === 0) {
        container.innerHTML = '<p style="color: var(--gray-600); text-align: center;">No hay correos registrados</p>';
        return;
    }
    
    correos.forEach(correo => {
        const item = document.createElement('div');
        item.className = 'list-item';
        item.innerHTML = `
            <div class="list-item-content">
                <div class="list-item-icon">📧</div>
                <div class="list-item-text">
                    <div class="list-item-title">${correo}</div>
                </div>
            </div>
        `;
        container.appendChild(item);
    });
}

function formatNumber(num) {
    if (num === null || num === undefined) return 'N/A';
    return parseFloat(num).toLocaleString('es-PE', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}


function formatDate(dateStr) {
    if (!dateStr) return null;
    try {
        const date = new Date(dateStr);
        return date.toLocaleDateString('es-PE', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
    } catch {
        return dateStr;
    }
}

function showLoading() {
    loading.style.display = 'block';
    searchBtn.disabled = true;
}


function hideLoading() {
    loading.style.display = 'none';
    searchBtn.disabled = false;
}


function showError(message) {
    errorMessage.textContent = message;
    errorAlert.style.display = 'flex';
    errorAlert.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}


function hideError() {
    errorAlert.style.display = 'none';
}


function showResults() {
    results.style.display = 'block';
    results.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}


function hideResults() {
    results.style.display = 'none';
}


function closeAlert(alertId) {
    document.getElementById(alertId).style.display = 'none';
}


window.closeAlert = closeAlert;