const API = 'http://localhost:8000';
let story = null;

const $ = id => document.getElementById(id);

$('fetchBtn').onclick = async () => {
    const creds = {
        api_key: $('apiKey').value,
        username: $('username').value,
        email: $('email').value,
        project_url: $('jiraUrl').value,
        story_id: $('storyId').value
    };
    
    const resp = await fetch(`${API}/fetch-story`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(creds)
    });
    
    if (resp.ok) {
        story = await resp.json();
        $('storyTitle').innerText = story.title;
        $('storyDesc').innerText = story.description;
        $('storySection').classList.remove('hidden');
    } else {
        alert('Failed to fetch');
    }
};

$('genManualBtn').onclick = async () => {
    const resp = await fetch(`${API}/generate-manual-testcases`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            groq_key: $('groqKey').value,
            story_title: story.title,
            story_description: story.description
        })
    });
    
    if (resp.ok) {
        const data = await resp.json();
        const cases = data.test_cases || data;
        const body = $('tcBody');
        body.innerHTML = '';
        cases.forEach(c => {
            const tr = document.createElement('tr');
            tr.innerHTML = `<td>${c['Test Case Id']}</td><td>${c['Test Case Description']}</td><td>${c['Steps']}</td><td>${c['Expected Result']}</td><td></td><td></td>`;
            body.appendChild(tr);
        });
        $('manualResult').classList.remove('hidden');
        $('codeResult').classList.add('hidden');
        $('resultSection').classList.remove('hidden');
    }
};

$('genPlaywrightBtn').onclick = async () => {
    const resp = await fetch(`${API}/generate-playwright-script`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            groq_key: $('groqKey').value,
            story_title: story.title,
            story_description: story.description
        })
    });
    
    if (resp.ok) {
        const data = await resp.json();
        $('codeResult').querySelector('code').innerText = data.script;
        $('codeResult').classList.remove('hidden');
        $('manualResult').classList.add('hidden');
        $('resultSection').classList.remove('hidden');
    }
};

$('downloadCsv').onclick = () => {
    const rows = document.querySelectorAll('table tr');
    let csv = Array.from(rows).map(r => Array.from(r.querySelectorAll('th,td')).map(c => `"${c.innerText}"`).join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'test_cases.csv';
    a.click();
};
