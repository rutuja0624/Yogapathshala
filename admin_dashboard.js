// admin_dashboard.js (FINAL REVISION FOR DYNAMIC PROGRESS)

let sortKey = null;
let sortDir = 1;

const tbody = document.querySelector("#userTable tbody");
const searchBox = document.querySelector("#searchBox");
const levelFilter = document.querySelector("#levelFilter");
const statusFilter = document.querySelector("#statusFilter");

// NOTE: We assume the 'users', 'stats', and 'levelData' arrays are populated 
// correctly by the PHP script's inline JSON.

// --- 1. FILTERING AND SORTING LOGIC ---
function renderTable() {

      const uniqueUsers = [];
    const seenEmails = new Set();

    users.forEach(u => {
        if (u.email && !seenEmails.has(u.email)) {
            seenEmails.add(u.email);
            uniqueUsers.push(u);
        }
    });    

    let filtered = users.filter(u => {
        let matchesSearch = u.name.toLowerCase().includes(searchBox.value.toLowerCase()) || 
                            u.email.toLowerCase().includes(searchBox.value.toLowerCase());
        
        // CRITICAL FIX 1: Use the derived_level for filtering, not the outdated u.level
        let userLevel = u.derived_level ? u.derived_level.toLowerCase() : 'not started';
        let filterValue = levelFilter.value.toLowerCase();

        let matchesLevel = filterValue === "all" || userLevel === filterValue;
        
        let matchesStatus = statusFilter.value === "all" || u.status === statusFilter.value;
        return matchesSearch && matchesLevel && matchesStatus;
    });

    if (sortKey) {
        filtered.sort((a,b) => {
            // Check if the sort key is for the derived level, otherwise use generic key
            let valA = (sortKey === 'level') ? a.derived_level : a[sortKey];
            let valB = (sortKey === 'level') ? b.derived_level : b[sortKey];
            
            if (valA < valB) return -1 * sortDir;
            if (valA > valB) return 1 * sortDir;
            return 0;
        });
    }

    tbody.innerHTML = "";
    filtered.forEach(u => {
        let tr = document.createElement("tr");
        tr.innerHTML = `
            <td><img src="${u.photo}" alt="${u.name}"></td>
            <td>${highlightMatch(u.name)}</td>
            <td>${highlightMatch(u.email)}</td>
            <td>${u.derived_level || 'Not Started'}</td>
            <td>
                <div class="progressBar"><div class="progressFill" style="width:${u.progress_percent}%"></div></div>
                ${Math.round(u.progress_percent || 0)}%
            </td>
            <td>${u.sessions || 0}</td>
            <td>${u.status || 'inactive'}</td>
        `;
        tbody.appendChild(tr);
    });

    // We no longer need to call updateStats() or populateUserTable() here, 
    // as the initial PHP data structure handles the table render and the stats update 
    // is called on window.onload. We only need to render charts based on the filtered data.
    renderCharts(filtered);
}

function highlightMatch(text) {
    const term = searchBox.value.trim();
    if (!term) return text;
    const regex = new RegExp(`(${term})`, "gi");
    return text.replace(regex, `<mark>$1</mark>`);
}


// --- 2. CHART RENDERING LOGIC ---

function renderCharts(data) {
    const ctxLevel = document.getElementById('levelChart').getContext('2d');
    const ctxSessions = document.getElementById('sessionsChart').getContext('2d');
    const ctxStatus = document.getElementById('statusChart').getContext('2d');
    const ctxHeatmap = document.getElementById('heatmapChart').getContext('2d');

    if (window.levelChartObj) window.levelChartObj.destroy();
    if (window.sessionsChartObj) window.sessionsChartObj.destroy();
    if (window.statusChartObj) window.statusChartObj.destroy();
    if (window.heatmapChartObj) window.heatmapChartObj.destroy();

    // CRITICAL FIX 3: Level Distribution - Use the PHP-precalculated global 'levelData' 
    // when rendering charts on initial load and when filter is "all".
    // When filtered, recalculate based on the visible 'data' array.
    
    let chartDataLevel;
    let countsLevel = {beginner:0, moderate:0, advanced:0, 'not started': 0};

    if (levelFilter.value === "all" && !searchBox.value) {
        // Use PHP's full tally if no filters are active (for accurate percentages)
        chartDataLevel = levelData;
    } else {
        // Recalculate based on filtered data array
        data.forEach(u => {
            let level = u.derived_level ? u.derived_level.toLowerCase() : 'not started';
            if(countsLevel.hasOwnProperty(level)) {
                countsLevel[level]++;
            } else {
                countsLevel['not started']++;
            }
        });
        // Remove 0 counts for a cleaner chart
        chartDataLevel = countsLevel;
        for (const key in chartDataLevel) {
            if (chartDataLevel[key] === 0) delete chartDataLevel[key];
        }
    }

    const levelLabels = Object.keys(chartDataLevel).map(label => {
        return label.charAt(0).toUpperCase() + label.slice(1);
    });

    const levelColors = {
        'Beginner': '#a7f3d0', 
        'Moderate': '#fde68a', 
        'Advanced': '#ddd6fe',
        'Not Started': '#cccccc' 
    };

    window.levelChartObj = new Chart(ctxLevel,{
        type:'pie',
        data:{
            labels: levelLabels,
            datasets:[{
                data: Object.values(chartDataLevel),
                backgroundColor: levelLabels.map(label => levelColors[label] || '#999999')
            }]
        },
        options:{
            responsive:true,
            maintainAspectRatio:true,
            plugins:{legend:{position:'bottom'}},
        }
    });

    // Sessions per User (UNCHANGED, but uses filtered data 'data')
    window.sessionsChartObj = new Chart(ctxSessions,{
        type:'bar',
        data:{
            labels:data.map(u=>u.name),
            datasets:[{label:'Sessions', data:data.map(u=>u.sessions), backgroundColor:'#86efac'}]
        },
        options:{
            responsive:true,
            maintainAspectRatio:true,
            scales:{
                y:{beginAtZero:true, ticks:{precision:0}}
            }
        }
    });

    // Status (UNCHANGED, but uses filtered data 'data')
    let statusCount = {active:0, inactive:0};
    data.forEach(u=>statusCount[u.status] = (statusCount[u.status] || 0) + 1); // Fix for undefined status
    window.statusChartObj = new Chart(ctxStatus,{
        type:'doughnut',
        data:{
            labels:["Active","Inactive"],
            datasets:[{data:[statusCount.active,statusCount.inactive], backgroundColor:["#22c55e","#ef4444"]}]
        },
        options:{
            responsive:true,
            maintainAspectRatio:true,
            plugins:{legend:{position:'bottom'}}
        }
    });

    // User Engagement Heatmap (UNCHANGED, but uses filtered data 'data')
    const days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
    let heatData = [0,0,0,0,0,0,0];
    data.forEach(u=>{
        for(let i=0;i<(u.sessions || 0);i++){ // Use u.sessions || 0 for safety
            let day = i % 7;
            heatData[day]++;
        }
    });
    window.heatmapChartObj = new Chart(ctxHeatmap,{
        type:'bar',
        data:{
            labels:days,
            datasets:[{label:'Sessions per Day', data:heatData, backgroundColor:'#a78bfa'}]
        },
        options:{
            responsive:true,
            maintainAspectRatio:true,
            scales:{
                y:{beginAtZero:true, ticks:{precision:0}}
            }
        }
    });
}


// --- 3. INITIALIZATION AND EVENT HANDLERS (UNCHANGED) ---

// CSV Export (UNCHANGED)
document.getElementById('exportBtn').addEventListener('click', function() {
    if (!users || users.length === 0) return;

    let csvContent = "data:text/csv;charset=utf-8,";

    // Add header row
    csvContent += "Name,Email,Derived Level,Progress,Sessions,Status\n"; // Update header for clarity

    // Add user rows
    users.forEach(user => {
        const row = [
            `"${user.name}"`,
            `"${user.email}"`,
            // Use the derived level for export
            `"${user.derived_level || user.level}"`, 
            `"${user.progress_percent ?? 0}"`,
            `"${user.sessions ?? 0}"`,
            `"${user.status ?? ''}"`
        ].join(",");

        csvContent += row + "\n";
    });

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", "users_data.csv");
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
});


// Sorting (UNCHANGED logic, but applies to derived_level via renderTable)
document.querySelectorAll("#userTable th[data-sort]").forEach(th=>{
    th.onclick = ()=>{
        const key = th.getAttribute("data-sort");
        // We map the 'level' column click to the 'derived_level' property for sorting
        const actualKey = (key === 'level') ? 'derived_level' : key;
        
        if(sortKey === actualKey){sortDir*=-1;}else{sortKey=actualKey; sortDir=1;}
        renderTable();
    };
});

// Filters (UNCHANGED)
searchBox.oninput = renderTable;
levelFilter.onchange = renderTable;
statusFilter.onchange = renderTable;

// Stat cards click (UNCHANGED)
document.getElementById("cardTotal").onclick = () => {
    searchBox.value = "";
    levelFilter.value = "all";
    statusFilter.value = "all";
    renderTable();
    document.getElementById("userTableSection").scrollIntoView({ behavior: "smooth" });
};

document.getElementById("cardActive").onclick = ()=>{
    searchBox.value=""; levelFilter.value="all"; statusFilter.value="active"; renderTable();
};
document.getElementById("cardProgress").onclick = ()=>{
    sortKey="progress_percent"; sortDir=-1; renderTable();
};
document.getElementById("cardSessions").onclick = ()=>{
    sortKey="sessions"; sortDir=-1; renderTable();
};

// Back to Top button (UNCHANGED)
document.getElementById("backToTopBtn").onclick = () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
};

window.onload = function () {
    // Initial Stat card population (using PHP provided stats object)
    if (typeof stats !== 'undefined' && stats !== null) {
        document.getElementById("totalUsers").innerText = stats.total_users;
        document.getElementById("activeUsers").innerText = stats.active_users;
        document.getElementById("avgProgress").innerText = Math.round(stats.avg_progress) + "%";
        document.getElementById("totalSessions").innerText = stats.total_sessions;
    } else {
        console.error("Stats not defined");
    }
    
    // Initial render of the table and charts
    renderTable();
};