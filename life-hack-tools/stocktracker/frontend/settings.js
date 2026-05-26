let users = [];

async function loadUsersSettings() {
    try {
        const res = await fetch(`${API_URL}/users`);
        users = await res.json();
        
        displayUsersTable();
        displayDefaultUserSelect();
        showCurrentDefault();
    } catch (err) {
        console.error('Failed to load users:', err);
    }
}

function displayUsersTable() {
    const table = document.getElementById('usersList');
    table.innerHTML = '<tr><th>Name</th><th>Email</th><th>Action</th></tr>';
    
    users.forEach(user => {
        const row = table.insertRow();
        row.innerHTML = `
            <td>${user["name"]}</td>
            <td>${user["email"] || '-'}</td>
            <td><button class="btn-remove" onclick="deleteUser(${user["id"]}, '${user["name"]}')">Delete</button></td>
        `;
    });
}

function displayDefaultUserSelect() {
    const select = document.getElementById('defaultUserSelect');
    select.innerHTML = '<option value="">Select Default User</option>';
    
    users.forEach(user => {
        const option = document.createElement('option');
        option.value = user["id"];
        option.textContent = user["name"];
        select.appendChild(option);
    });

    // Set current default
    const defaultUser = getCookie('defaultUser');
    if (defaultUser) {
        select.value = defaultUser;
    }
}

function showCurrentDefault() {
    const defaultUser = getCookie('defaultUser');
    const defaultText = document.getElementById('currentDefault');
    
    if (defaultUser) {
        const user = users.find(u => u["id"] == defaultUser);
        if (user) {
            defaultText.textContent = `✓ Current default: ${user["name"]}`;
        }
    } else {
        defaultText.textContent = 'No default user set';
    }
}

async function createUser() {
    const name = document.getElementById('userName').value.trim();
    const email = document.getElementById('userEmail').value.trim();

    if (!name) {
        alert('Please enter a name');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/users`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email })
        });

        const result = await response.json();
        alert('User created successfully!');
        
        document.getElementById('userName').value = '';
        document.getElementById('userEmail').value = '';
        
        await loadUsersSettings();
    } catch (err) {
        alert('Failed to create user: ' + err.message);
    }
}

async function deleteUser(userId, userName) {
    if (confirm(`Delete user "${userName}"? This cannot be undone.`)) {
        try {
            const response = await fetch(`${API_URL}/users/${userId}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                alert('User deleted successfully!');
                
                // Clear default if it was the deleted user
                if (getCookie('defaultUser') == userId) {
                    setCookie('defaultUser', '');
                }
                
                await loadUsersSettings();
            }
        } catch (err) {
            alert('Failed to delete user: ' + err.message);
        }
    }
}

function setDefaultUser() {
    const userId = document.getElementById('defaultUserSelect').value;
    
    if (userId) {
        setCookie('defaultUser', userId);
        showCurrentDefault();
        alert('Default user updated!');
    }
}

function toggleMenu() {
    const menu = document.getElementById('menu');
    menu.classList.toggle('active');
}

function logout() {
    setCookie('defaultUser', '');
    alert('Logged out successfully!');
    window.location.href = 'index.html';
}

// Cookie functions
function setCookie(name, value, days = 365) {
    const date = new Date();
    date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
    const expires = "expires=" + date.toUTCString();
    document.cookie = name + "=" + value + ";" + expires + ";path=/";
}

function getCookie(name) {
    const nameEQ = name + "=";
    const cookies = document.cookie.split(';');
    for(let i = 0; i < cookies.length; i++) {
        let cookie = cookies[i].trim();
        if (cookie.indexOf(nameEQ) === 0) return cookie.substring(nameEQ.length);
    }
    return null;
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', loadUsersSettings);