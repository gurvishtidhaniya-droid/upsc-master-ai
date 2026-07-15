/**
 * UPSC & State PCS Master AI Platform
 * Frontend Application Core Controller (Single Page Application Logic)
 */

class UPSCApp {
    constructor() {
        this.apiBase = 'http://127.0.0.1:8000/api/v1';
        this.tokenKey = 'upsc_access_token';
        this.userKey = 'upsc_user_profile';
        this.themeKey = 'upsc_theme';
        
        this.token = localStorage.getItem(this.tokenKey);
        this.user = JSON.parse(localStorage.getItem(this.userKey) || 'null');
        
        this.activeProjectId = null;
        this.activeChatSessionId = null;

        // Bind UI Elements
        this.appContainer = document.getElementById('app-container');
        this.authContainer = document.getElementById('auth-container');
        this.toast = document.getElementById('toast');
        this.toastMsg = document.getElementById('toast-msg');
        this.toastIcon = document.getElementById('toast-icon');
        
        this.init();
    }

    init() {
        // Initialize Theme
        const activeTheme = localStorage.getItem(this.themeKey) || 'dark';
        document.documentElement.setAttribute('data-theme', activeTheme);
        this.updateThemeToggleIcon(activeTheme);

        // Bind Theme Toggle Action
        document.getElementById('theme-toggle').addEventListener('click', () => this.toggleTheme());

        // Setup Auth Listeners
        this.setupAuthForms();
        
        // Setup View Navigation
        this.setupNavigation();

        // Setup API Content Forms
        this.setupContentForms();

        // Setup Ingestion Dropzone
        this.setupDropzone();

        // Verify Session on Load
        this.checkAuthStatus();

        // Check backend server health
        this.checkBackendHealth();
    }

    /* --- THEME MANAGEMENT --- */
    toggleTheme() {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem(this.themeKey, next);
        this.updateThemeToggleIcon(next);
        this.showToast(`Theme switched to ${next} mode`, 'info');
    }

    updateThemeToggleIcon(theme) {
        const btn = document.getElementById('theme-toggle');
        if (theme === 'dark') {
            btn.innerHTML = '<i data-lucide="sun"></i>';
        } else {
            btn.innerHTML = '<i data-lucide="moon"></i>';
        }
        lucide.createIcons();
    }

    /* --- AUTHENTICATION FLOW --- */
    setupAuthForms() {
        const tabLogin = document.getElementById('tab-login');
        const tabRegister = document.getElementById('tab-register');
        const formLogin = document.getElementById('form-login');
        const formRegister = document.getElementById('form-register');
        const authError = document.getElementById('auth-error-msg');

        // Tab Switching
        tabLogin.addEventListener('click', () => {
            tabLogin.classList.add('active');
            tabRegister.classList.remove('active');
            formLogin.classList.add('active');
            formRegister.classList.remove('active');
            authError.classList.add('hidden');
        });

        tabRegister.addEventListener('click', () => {
            tabRegister.classList.add('active');
            tabLogin.classList.remove('active');
            formRegister.classList.add('active');
            formLogin.classList.remove('active');
            authError.classList.add('hidden');
        });

        // Submit Login Form
        formLogin.addEventListener('submit', async (e) => {
            e.preventDefault();
            authError.classList.add('hidden');
            const email = document.getElementById('login-email').value;
            const password = document.getElementById('login-password').value;

            try {
                const response = await fetch(`${this.apiBase}/auth/token`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                    body: new URLSearchParams({ username: email, password: password })
                });

                const data = await response.json();
                if (response.ok) {
                    this.token = data.access_token;
                    this.user = { email: email, role: data.role || 'aspirant', name: data.name || email };
                    localStorage.setItem(this.tokenKey, this.token);
                    localStorage.setItem(this.userKey, JSON.stringify(this.user));
                    
                    this.checkAuthStatus();
                    this.showToast('Successfully logged in!', 'success');
                } else {
                    authError.innerText = data.detail || 'Login failed. Please check credentials.';
                    authError.classList.remove('hidden');
                }
            } catch (err) {
                authError.innerText = 'Unable to connect to backend server.';
                authError.classList.remove('hidden');
            }
        });

        // Submit Register Form
        formRegister.addEventListener('submit', async (e) => {
            e.preventDefault();
            authError.classList.add('hidden');
            const name = document.getElementById('register-name').value;
            const email = document.getElementById('register-email').value;
            const password = document.getElementById('register-password').value;
            const role = document.getElementById('register-role').value;

            try {
                const headers = { 'Content-Type': 'application/json' };
                // Pass setup key for administrative registrations
                if (role === 'admin' || role === 'editor') {
                    headers['X-Setup-Key'] = 'SUPER_SECRET_UPSC_MASTER_TOKEN_OS_KEY_2026';
                }

                const response = await fetch(`${this.apiBase}/auth/register`, {
                    method: 'POST',
                    headers: headers,
                    body: JSON.stringify({ email, password, full_name: name, role })
                });

                const data = await response.json();
                if (response.ok) {
                    this.showToast('Registration successful! Please log in.', 'success');
                    tabLogin.click();
                } else {
                    authError.innerText = data.detail || 'Registration failed.';
                    authError.classList.remove('hidden');
                }
            } catch (err) {
                authError.innerText = 'Unable to connect to backend server.';
                authError.classList.remove('hidden');
            }
        });

        // Bind Logout Button
        document.getElementById('btn-logout').addEventListener('click', () => this.logout());
    }

    checkAuthStatus() {
        if (this.token && this.user) {
            this.authContainer.classList.add('hidden');
            this.appContainer.classList.remove('hidden');
            
            // Populate profile badge details
            document.getElementById('current-user-name').innerText = this.user.name || this.user.email;
            document.getElementById('current-user-role').innerText = this.user.role;
            
            // Initial data pull
            this.loadProjects();
            this.loadPrompts();
            this.loadUserSettings();
            this.loadIndexedSources();
        } else {
            this.appContainer.classList.add('hidden');
            this.authContainer.classList.remove('hidden');
        }
    }

    logout() {
        this.token = null;
        this.user = null;
        localStorage.removeItem(this.tokenKey);
        localStorage.removeItem(this.userKey);
        this.checkAuthStatus();
        this.showToast('Logged out successfully.', 'info');
    }

    /* --- NAVIGATION --- */
    setupNavigation() {
        const navItems = document.querySelectorAll('.nav-item');
        navItems.forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const viewName = item.getAttribute('data-view');
                this.navigateTo(viewName);
            });
        });
    }

    navigateTo(viewName) {
        // Toggle Nav Items
        document.querySelectorAll('.nav-item').forEach(nav => {
            if (nav.getAttribute('data-view') === viewName) {
                nav.classList.add('active');
            } else {
                nav.classList.remove('active');
            }
        });

        // Toggle Content Views
        document.querySelectorAll('.content-view').forEach(view => {
            if (view.id === `view-${viewName}`) {
                view.classList.add('active');
            } else {
                view.classList.remove('active');
            }
        });

        // Update Title Header
        const titleMap = {
            'dashboard': 'Dashboard Overview',
            'ai-chat': 'ChatGPT-style Portal',
            'knowledge-library': 'Knowledge Base & Ingestion',
            'book-writer': 'coaching-grade Book Writer',
            'notes-generator': 'Notes Generator',
            'mcq-generator': 'Prelims MCQ Generator',
            'mains-generator': 'Mains Answer Generator',
            'current-affairs': 'Daily Current Affairs Summarizer',
            'prompt-library': 'System Prompt Library',
            'projects': 'Study Workspace Projects',
            'downloads': 'Downloads Library',
            'settings': 'Settings Portal'
        };

        document.getElementById('view-title').innerText = titleMap[viewName] || 'Dashboard';
        
        // Execute specific view setups
        if (viewName === 'ai-chat') {
            this.loadChatSessions();
        } else if (viewName === 'projects') {
            this.loadProjects();
        } else if (viewName === 'prompt-library') {
            this.loadPrompts();
        }
        
        lucide.createIcons();
    }

    /* --- PROJECTS MANAGEMENT --- */
    async loadProjects() {
        try {
            const res = await fetch(`${this.apiBase}/projects`, {
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            const data = await res.json();
            if (res.ok) {
                const headerSelect = document.getElementById('header-project-select');
                const gridContainer = document.getElementById('projects-container-grid');
                
                headerSelect.innerHTML = '';
                gridContainer.innerHTML = '';
                
                data.forEach(p => {
                    // Populate header dropdown
                    const opt = document.createElement('option');
                    opt.value = p.id;
                    opt.innerText = p.name;
                    if (this.activeProjectId === p.id) {
                        opt.selected = true;
                    }
                    headerSelect.appendChild(opt);
                    
                    // Populate project workspace grid select
                    const card = document.createElement('div');
                    card.className = `project-card-option ${this.activeProjectId === p.id ? 'active' : ''}`;
                    card.innerHTML = `
                        <div class="project-card-info" onclick="app.switchProject(${p.id})">
                            <i data-lucide="folder"></i>
                            <span>${p.name}</span>
                        </div>
                        ${p.name !== 'General' ? `<button class="project-card-delete-btn" onclick="app.deleteProject(${p.id})"><i data-lucide="trash-2"></i></button>` : ''}
                    `;
                    gridContainer.appendChild(card);
                });
                
                if (this.activeProjectId === null && data.length > 0) {
                    this.activeProjectId = data[0].id;
                    headerSelect.value = this.activeProjectId;
                }
                
                lucide.createIcons();
            }
        } catch (err) {
            console.error('Failed to load projects:', err);
        }
    }

    async switchProject(projectId) {
        this.activeProjectId = projectId;
        document.getElementById('header-project-select').value = projectId;
        this.loadProjects();
        this.loadChatSessions();
        this.showToast('Workspace switched successfully.', 'success');
    }

    async deleteProject(projectId) {
        if (!confirm('Are you sure you want to delete this project workspace? all its chat histories will be removed.')) return;
        try {
            const res = await fetch(`${this.apiBase}/projects/${projectId}`, {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            if (res.ok) {
                this.showToast('Project deleted.', 'info');
                if (this.activeProjectId === projectId) {
                    this.activeProjectId = null;
                }
                this.loadProjects();
            }
        } catch (err) {
            this.showToast('Deletion failed.', 'error');
        }
    }

    /* --- CHAT SESSIONS & STREAMING --- */
    async loadChatSessions() {
        try {
            const res = await fetch(`${this.apiBase}/chats?project_id=${this.activeProjectId || ''}`, {
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            const data = await res.json();
            if (res.ok) {
                const list = document.getElementById('chat-sessions-list');
                list.innerHTML = '';
                
                document.getElementById('stat-chats-count').innerText = data.length;
                
                data.forEach(s => {
                    const item = document.createElement('div');
                    item.className = `chat-session-item ${this.activeChatSessionId === s.id ? 'active' : ''}`;
                    item.onclick = () => this.selectChatSession(s.id);
                    item.innerHTML = `
                        <span class="chat-session-title">${s.title}</span>
                        <i data-lucide="message-square" style="width: 14px; height: 14px;"></i>
                    `;
                    list.appendChild(item);
                });
                lucide.createIcons();
            }
        } catch (err) {
            console.error('Failed to load chats:', err);
        }
    }

    async selectChatSession(sessionId) {
        this.activeChatSessionId = sessionId;
        this.loadChatSessions();
        
        const container = document.getElementById('chat-messages-container');
        container.innerHTML = '<div class="text-center text-muted">Loading conversations...</div>';
        
        try {
            const res = await fetch(`${this.apiBase}/chats/${sessionId}/messages`, {
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            const data = await res.json();
            if (res.ok) {
                container.innerHTML = '';
                if (data.length === 0) {
                    container.innerHTML = `
                        <div class="chat-welcome-screen">
                            <div class="welcome-icon"><i data-lucide="message-square"></i></div>
                            <h4>Chat Session Initialized</h4>
                            <p>Ask a question below to start.</p>
                        </div>
                    `;
                    lucide.createIcons();
                    return;
                }
                
                data.forEach(m => {
                    this.appendChatMessageBubble(m.role, m.content);
                });
                this.scrollChatToBottom();
            }
        } catch (err) {
            container.innerHTML = '<div class="text-center text-error">Failed to load message history.</div>';
        }
    }

    appendChatMessageBubble(role, content) {
        const container = document.getElementById('chat-messages-container');
        
        // Remove welcome screen if exists
        const welcome = container.querySelector('.chat-welcome-screen');
        if (welcome) welcome.remove();

        const bubble = document.createElement('div');
        bubble.className = `chat-message-bubble ${role}`;
        
        const avatarIcon = role === 'user' ? 'user' : 'graduation-cap';
        
        bubble.innerHTML = `
            <div class="chat-bubble-avatar">
                <i data-lucide="${avatarIcon}"></i>
            </div>
            <div class="chat-bubble-content markdown-preview">
                ${marked.parse(content)}
            </div>
        `;
        container.appendChild(bubble);
        lucide.createIcons();
    }

    scrollChatToBottom() {
        const container = document.getElementById('chat-messages-container');
        container.scrollTop = container.scrollHeight;
    }

    async sendChatMessage() {
        const input = document.getElementById('chat-message-input');
        const content = input.value.trim();
        if (!content) return;
        
        if (!this.activeChatSessionId) {
            // Auto create session
            const title = content.substring(0, 30) + (content.length > 30 ? '...' : '');
            await this.createNewChatSession(title);
        }

        // Disable input
        input.value = '';
        input.disabled = true;
        document.getElementById('chat-send-btn').disabled = true;

        // Append User bubble
        this.appendChatMessageBubble('user', content);
        this.scrollChatToBottom();

        // Create Assistant bubble for streaming
        const container = document.getElementById('chat-messages-container');
        const bubble = document.createElement('div');
        bubble.className = `chat-message-bubble assistant`;
        bubble.innerHTML = `
            <div class="chat-bubble-avatar">
                <i data-lucide="graduation-cap"></i>
            </div>
            <div class="chat-bubble-content markdown-preview" id="streaming-text-node">
                <span class="text-muted">Analyzing library sources...</span>
            </div>
        `;
        container.appendChild(bubble);
        lucide.createIcons();
        this.scrollChatToBottom();

        const streamingNode = document.getElementById('streaming-text-node');
        const useRag = document.getElementById('chat-use-rag').checked;

        try {
            const response = await fetch(`${this.apiBase}/chats/${this.activeChatSessionId}/messages`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.token}`
                },
                body: JSON.stringify({ content: content, use_rag: useRag })
            });

            if (!response.ok) {
                streamingNode.innerText = 'Failed to generate response.';
                return;
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder('utf-8');
            let accumulated = '';
            streamingNode.innerHTML = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                
                const chunk = decoder.decode(value, { stream: true });
                accumulated += chunk;
                streamingNode.innerHTML = marked.parse(accumulated);
                this.scrollChatToBottom();
            }

        } catch (err) {
            streamingNode.innerText = 'Connection interrupted during streaming.';
        } finally {
            input.disabled = false;
            document.getElementById('chat-send-btn').disabled = false;
            input.focus();
            
            // Clean up ID of streaming node so new ones don't collide
            streamingNode.removeAttribute('id');
        }
    }

    async createNewChatSession(title) {
        try {
            const res = await fetch(`${this.apiBase}/chats`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${this.token}`
                },
                body: JSON.stringify({ title: title, project_id: this.activeProjectId })
            });
            const data = await res.json();
            if (res.ok) {
                this.activeChatSessionId = data.session_id;
                await this.loadChatSessions();
                await this.selectChatSession(data.session_id);
            }
        } catch (err) {
            this.showToast('Failed to create chat session.', 'error');
        }
    }

    /* --- DRAG & DROP FILE UPLOAD --- */
    setupDropzone() {
        const dropzone = document.getElementById('upload-dropzone');
        const uploader = document.getElementById('file-uploader');

        dropzone.addEventListener('click', () => uploader.click());
        
        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.add('dragover');
        });

        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('dragover');
        });

        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('dragover');
            const files = e.dataTransfer.files;
            this.uploadFiles(files);
        });

        uploader.addEventListener('change', () => {
            this.uploadFiles(uploader.files);
        });
    }

    async uploadFiles(files) {
        const progressList = document.getElementById('upload-progress-list');
        
        for (let i = 0; i < files.length; i++) {
            const file = files[i];
            
            // Create progress bar card
            const progressId = `progress-${Date.now()}-${i}`;
            const card = document.createElement('div');
            card.className = 'progress-bar-wrapper';
            card.id = progressId;
            card.innerHTML = `
                <div class="progress-info">
                    <span>${file.name}</span>
                    <span id="${progressId}-pct">0%</span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill" id="${progressId}-fill"></div>
                </div>
            `;
            progressList.appendChild(card);

            const formData = new FormData();
            formData.append('file', file);
            
            try {
                // We use XMLHttpRequest to get actual upload progress updates
                const xhr = new XMLHttpRequest();
                xhr.open('POST', `${this.apiBase}/rag/ingest`, true);
                xhr.setRequestHeader('Authorization', `Bearer ${this.token}`);
                
                xhr.upload.onprogress = (e) => {
                    if (e.lengthComputable) {
                        const pct = Math.round((e.loaded / e.total) * 100);
                        document.getElementById(`${progressId}-pct`).innerText = `${pct}%`;
                        document.getElementById(`${progressId}-fill`).style.width = `${pct}%`;
                    }
                };

                xhr.onreadystatechange = () => {
                    if (xhr.readyState === 4) {
                        if (xhr.status === 200) {
                            this.showToast(`Indexed: ${file.name}`, 'success');
                            card.remove();
                            this.loadIndexedSources();
                        } else {
                            this.showToast(`Failed to index: ${file.name}`, 'error');
                            card.querySelector('.progress-fill').style.backgroundColor = 'var(--error-color)';
                        }
                    }
                };
                
                xhr.send(formData);
            } catch (err) {
                this.showToast('Upload failed.', 'error');
            }
        }
    }

    /* --- KNOWLEDGE BASE / SOURCES --- */
    async loadIndexedSources() {
        try {
            const res = await fetch(`${this.apiBase}/rag/sources`, {
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            const data = await res.json();
            if (res.ok) {
                // Populate counts
                document.getElementById('stat-documents-count').innerText = data.length;
                
                const tbody = document.getElementById('table-indexed-sources-lib');
                tbody.innerHTML = '';
                
                if (data.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="2" class="text-center text-muted">No reference files indexed yet.</td></tr>';
                    return;
                }
                
                data.forEach(source => {
                    const row = document.createElement('tr');
                    row.innerHTML = `
                        <td>${source}</td>
                        <td class="text-center">
                            <button class="project-card-delete-btn" title="Delete Index" onclick="app.deleteIndexedSource('${encodeURIComponent(source)}')">
                                <i data-lucide="trash-2"></i>
                            </button>
                        </td>
                    `;
                    tbody.appendChild(row);
                });
                lucide.createIcons();
            }
        } catch (err) {
            console.error('Failed to load indexed sources:', err);
        }
    }

    async deleteIndexedSource(sourcePath) {
        if (!confirm('Are you sure you want to remove this document from the RAG indexing system?')) return;
        try {
            const res = await fetch(`${this.apiBase}/rag/sources?source_file=${sourcePath}`, {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            if (res.ok) {
                this.showToast('Document index removed.', 'info');
                this.loadIndexedSources();
            }
        } catch (err) {
            this.showToast('Failed to delete source.', 'error');
        }
    }

    /* --- SAVED PROMPTS --- */
    async loadPrompts() {
        try {
            const res = await fetch(`${this.apiBase}/prompts`, {
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            const data = await res.json();
            if (res.ok) {
                const list = document.getElementById('prompts-container-list');
                list.innerHTML = '';
                
                if (data.length === 0) {
                    list.innerHTML = '<div class="text-center text-muted" style="grid-column: 1/-1;">No saved prompts in library.</div>';
                    return;
                }
                
                data.forEach(p => {
                    const item = document.createElement('div');
                    item.className = 'prompt-card-item';
                    item.innerHTML = `
                        <div>
                            <div class="prompt-card-header">
                                <h6>${p.title}</h6>
                                <span class="prompt-card-badge">${p.category}</span>
                            </div>
                            <p>${p.content}</p>
                        </div>
                        <div class="prompt-card-footer">
                            <button class="btn-secondary" onclick="app.usePromptTemplate(\`${p.content.replace(/`/g, '\\`').replace(/\n/g, '\\n')}\`)">
                                <i data-lucide="play"></i> Use Now
                            </button>
                            <button class="project-card-delete-btn" onclick="app.deletePrompt(${p.id})">
                                <i data-lucide="trash-2"></i>
                            </button>
                        </div>
                    `;
                    list.appendChild(item);
                });
                lucide.createIcons();
            }
        } catch (err) {
            console.error('Failed to load prompts:', err);
        }
    }

    usePromptTemplate(content) {
        this.navigateTo('ai-chat');
        const input = document.getElementById('chat-message-input');
        input.value = content;
        input.focus();
        this.showToast('Prompt template copied into chat input box.', 'info');
    }

    async deletePrompt(promptId) {
        try {
            const res = await fetch(`${this.apiBase}/prompts/${promptId}`, {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            if (res.ok) {
                this.showToast('Prompt deleted.', 'info');
                this.loadPrompts();
            }
        } catch (err) {
            this.showToast('Failed to delete prompt.', 'error');
        }
    }

    /* --- USER SETTINGS SYNC --- */
    async loadUserSettings() {
        try {
            const res = await fetch(`${this.apiBase}/settings`, {
                headers: { 'Authorization': `Bearer ${this.token}` }
            });
            const data = await res.json();
            if (res.ok) {
                document.getElementById('settings-provider').value = data.active_provider;
                document.getElementById('settings-model').value = data.active_model;
                document.getElementById('settings-openai-key').value = data.openai_key;
                document.getElementById('settings-gemini-key').value = data.gemini_key;
                document.getElementById('settings-claude-key').value = data.claude_key;
                document.getElementById('settings-instruction').value = data.system_instruction;
            }
        } catch (err) {
            console.error('Failed to load user settings:', err);
        }
    }

    /* --- GENERATIVE ACTION SUBMITS --- */
    setupContentForms() {
        // Chat Submit Action
        document.getElementById('chat-input-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.sendChatMessage();
        });
        
        // Chat textarea keypress support (Enter sends, Shift+Enter new line)
        document.getElementById('chat-message-input').addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendChatMessage();
            }
        });

        // Book Chapter Writer Submit
        document.getElementById('form-book-writer-gen').addEventListener('submit', async (e) => {
            e.preventDefault();
            const title = document.getElementById('book-writer-title').value;
            const exam = document.getElementById('book-writer-exam').value;
            const context = document.getElementById('book-writer-context').value;
            
            const resultsNode = document.getElementById('book-writer-results');
            const previewNode = document.getElementById('book-writer-content');
            
            resultsNode.classList.remove('hidden');
            previewNode.innerHTML = '<span class="text-muted">Drafting comprehensive syllabus book chapter... please wait (this takes up to a minute)</span>';
            
            try {
                const res = await fetch(`${this.apiBase}/generate/book`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ chapter_title: title, exam: exam, context: context })
                });
                const data = await res.json();
                if (res.ok) {
                    previewNode.innerHTML = marked.parse(data.generated_content);
                } else {
                    previewNode.innerText = data.detail || 'Failed to generate chapter.';
                }
            } catch (err) {
                previewNode.innerText = 'Connection to generation server failed.';
            }
        });

        // Notes Generator Submit
        document.getElementById('form-notes-gen').addEventListener('submit', async (e) => {
            e.preventDefault();
            const topic = document.getElementById('notes-topic').value;
            const format = document.getElementById('notes-type').value;
            const exam = document.getElementById('notes-exam').value;
            const context = document.getElementById('notes-context').value;

            const resultsNode = document.getElementById('notes-results');
            const previewNode = document.getElementById('notes-content');

            resultsNode.classList.remove('hidden');
            previewNode.innerHTML = '<span class="text-muted">Drafting study notes... please wait</span>';

            try {
                const res = await fetch(`${this.apiBase}/generate/notes`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ topic: topic, exam: exam, notes_type: format, context: context })
                });
                const data = await res.json();
                if (res.ok) {
                    previewNode.innerHTML = marked.parse(data.generated_content);
                } else {
                    previewNode.innerText = data.detail || 'Failed to generate notes.';
                }
            } catch (err) {
                previewNode.innerText = 'Connection to generation server failed.';
            }
        });

        // MCQ Generator Submit
        document.getElementById('form-mcq-gen-view').addEventListener('submit', async (e) => {
            e.preventDefault();
            const topic = document.getElementById('mcq-topic-view').value;
            const exam = document.getElementById('mcq-exam-view').value;
            const count = document.getElementById('mcq-count-view').value;

            const resultsNode = document.getElementById('mcq-results-view');
            const previewNode = document.getElementById('mcq-content-view');

            resultsNode.classList.remove('hidden');
            previewNode.innerHTML = '<span class="text-muted">Generating practice questions... please wait</span>';

            try {
                const res = await fetch(`${this.apiBase}/generate/mcq`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ topic: topic, exam: exam, count: parseInt(count) })
                });
                const data = await res.json();
                if (res.ok) {
                    previewNode.innerHTML = marked.parse(data.mcqs);
                } else {
                    previewNode.innerText = data.detail || 'Failed to generate MCQs.';
                }
            } catch (err) {
                previewNode.innerText = 'Connection to generation server failed.';
            }
        });

        // Mains Generator Submit
        document.getElementById('form-mains-gen-view').addEventListener('submit', async (e) => {
            e.preventDefault();
            const question = document.getElementById('mains-question-view').value;
            const exam = document.getElementById('mains-exam-view').value;
            const context = document.getElementById('mains-context-view').value;

            const resultsNode = document.getElementById('mains-results-view');
            const previewNode = document.getElementById('mains-answer-content-view');

            resultsNode.classList.remove('hidden');
            previewNode.innerHTML = '<span class="text-muted">Composing Mains model answer... please wait</span>';

            try {
                const res = await fetch(`${this.apiBase}/generate/mains`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ question: question, exam: exam, context: context })
                });
                const data = await res.json();
                if (res.ok) {
                    previewNode.innerHTML = marked.parse(data.answer);
                } else {
                    previewNode.innerText = data.detail || 'Failed to generate Mains answer.';
                }
            } catch (err) {
                previewNode.innerText = 'Connection to generation server failed.';
            }
        });

        // Current Affairs Summarizer Submit
        document.getElementById('form-current-affairs').addEventListener('submit', async (e) => {
            e.preventDefault();
            const text = document.getElementById('ca-text').value;

            const resultsNode = document.getElementById('ca-results');
            const previewNode = document.getElementById('ca-content');

            resultsNode.classList.remove('hidden');
            previewNode.innerHTML = '<span class="text-muted">Synthesizing current affairs circular... please wait</span>';

            try {
                const res = await fetch(`${this.apiBase}/generate/notes`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ topic: 'Current Affairs circular', exam: 'UPSC GS-3 Relevance', notes_type: 'Short Notes', context: text })
                });
                const data = await res.json();
                if (res.ok) {
                    previewNode.innerHTML = marked.parse(data.generated_content);
                } else {
                    previewNode.innerText = data.detail || 'Failed to summarize text.';
                }
            } catch (err) {
                previewNode.innerText = 'Connection to server failed.';
            }
        });

        // Save Custom Prompt Submit
        document.getElementById('form-save-prompt').addEventListener('submit', async (e) => {
            e.preventDefault();
            const title = document.getElementById('prompt-title').value;
            const content = document.getElementById('prompt-content').value;
            const category = document.getElementById('prompt-category').value;

            try {
                const res = await fetch(`${this.apiBase}/prompts`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ title, content, category })
                });
                if (res.ok) {
                    this.showToast('Prompt saved successfully!', 'success');
                    document.getElementById('prompt-title').value = '';
                    document.getElementById('prompt-content').value = '';
                    document.getElementById('prompt-category').value = '';
                    this.loadPrompts();
                }
            } catch (err) {
                this.showToast('Failed to save prompt.', 'error');
            }
        });

        // Ingest directory from library view
        document.getElementById('form-ingest-dir-lib').addEventListener('submit', async (e) => {
            e.preventDefault();
            const path = document.getElementById('ingest-dir-path-lib').value;
            const status = document.getElementById('ingest-status-lib');
            
            status.innerText = 'Scanning directory files... please wait...';
            status.className = 'status-msg';
            status.classList.remove('hidden');

            try {
                const res = await fetch(`${this.apiBase}/rag/ingest/directory`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({ directory_path: path })
                });
                const data = await res.json();
                if (res.ok) {
                    status.innerText = `Ingestion complete. Total files scanned: ${data.total_found}, Skipped: ${data.skipped}.`;
                    status.className = 'status-msg success';
                    this.loadIndexedSources();
                } else {
                    status.innerText = data.detail || 'Ingestion failed.';
                    status.className = 'status-msg error';
                }
            } catch (err) {
                status.innerText = 'Server directory scan failed.';
                status.className = 'status-msg error';
            }
        });

        // Save Configurations Settings Submit
        document.getElementById('form-update-settings').addEventListener('submit', async (e) => {
            e.preventDefault();
            const provider = document.getElementById('settings-provider').value;
            const model = document.getElementById('settings-model').value;
            const openaiKey = document.getElementById('settings-openai-key').value;
            const geminiKey = document.getElementById('settings-gemini-key').value;
            const claudeKey = document.getElementById('settings-claude-key').value;
            const system = document.getElementById('settings-instruction').value;

            try {
                const res = await fetch(`${this.apiBase}/settings`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        active_provider: provider,
                        active_model: model,
                        openai_key: openaiKey,
                        gemini_key: geminiKey,
                        claude_key: claudeKey,
                        system_instruction: system
                    })
                });
                if (res.ok) {
                    this.showToast('Configurations saved successfully!', 'success');
                    this.loadUserSettings();
                } else {
                    this.showToast('Failed to save settings.', 'error');
                }
            } catch (err) {
                this.showToast('Unable to connect to server settings.', 'error');
            }
        });
    }

    /* --- SYSTEM NOTIFICATIONS (TOASTS) --- */
    showToast(message, type = 'info') {
        clearTimeout(this.toastTimeout);
        
        this.toastMsg.innerText = message;
        this.toast.className = `toast ${type}`;
        this.toast.classList.remove('hidden');

        // Dynamically update Lucide icon based on type
        const icons = {
            info: 'info',
            success: 'check-circle',
            warning: 'alert-triangle',
            error: 'x-circle'
        };
        this.toastIcon.setAttribute('data-lucide', icons[type] || 'info');
        lucide.createIcons();

        this.toastTimeout = setTimeout(() => {
            this.toast.classList.add('hidden');
        }, 4000);
    }

    /* --- UTILITIES --- */
    copyToClipboard(elementId) {
        const text = document.getElementById(elementId).innerText;
        navigator.clipboard.writeText(text).then(() => {
            this.showToast('Content copied to clipboard!', 'success');
        }).catch(err => {
            this.showToast('Failed to copy content.', 'error');
        });
    }

    downloadAs(elementId, filename) {
        const text = document.getElementById(elementId).innerText;
        const blob = new Blob([text], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.click();
        URL.revokeObjectURL(url);
        this.showToast('File download started!', 'success');
    }

    async checkBackendHealth() {
        try {
            const res = await fetch(`http://127.0.0.1:8000/`);
            const data = await res.json();
            if (res.ok && data.status === 'online') {
                document.getElementById('api-status-text').innerText = 'Backend: Connected';
                document.getElementById('api-status-text').parentElement.className = 'status-indicator online';
            }
        } catch (err) {
            document.getElementById('api-status-text').innerText = 'Backend: Offline';
            document.getElementById('api-status-text').parentElement.className = 'status-indicator offline';
        }
    }
}

// Instantiate application
const app = new UPSCApp();
