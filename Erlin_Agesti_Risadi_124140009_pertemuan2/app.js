'use strict';

// ===== Konfigurasi =====
const STORAGE_KEYS = { tasks: 'itera_tasks_v1', notes: 'itera_notes_v1' };
const API_URLS = {
  weather: 'https://api.open-meteo.com/v1/forecast?latitude=-5.36&longitude=105.31&current_weather=true',
  quote: 'https://dummyjson.com/quotes/random',
  todos: 'https://jsonplaceholder.typicode.com/todos?_limit=5'
};
const WEATHER_CODES = {
  0: 'Cerah', 1: 'Cerah berawan', 2: 'Berawan sebagian', 3: 'Berawan', 45: 'Berkabut', 48: 'Berkabut',
  51: 'Gerimis ringan', 53: 'Gerimis', 55: 'Gerimis lebat', 61: 'Hujan ringan', 63: 'Hujan sedang',
  65: 'Hujan lebat', 80: 'Hujan lokal', 81: 'Hujan lokal', 82: 'Hujan lebat lokal',
  95: 'Badai petir', 96: 'Badai petir', 99: 'Badai petir'
};

// Arrow function: mencegah injeksi HTML dari input pengguna
const escapeHTML = (text) => String(text).replace(/[&<>"']/g, (ch) =>
  ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
const makeId = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;

// ===== Model data =====
class TaskItem {
  // Destructuring pada parameter + nilai default
  constructor({ id = makeId(), title, category = 'Tugas', due = '', completed = false, createdAt = Date.now() }) {
    this.id = id;
    this.title = title;
    this.category = category; // 'Tugas' | 'Kuliah' | 'Catatan'
    this.due = due;
    this.completed = completed;
    this.createdAt = createdAt;
  }
  // Spread operator: salinan baru, bukan mutasi objek lama
  withChanges(changes) { return new TaskItem({ ...this, ...changes }); }
  toggle() { return this.withChanges({ completed: !this.completed }); }
}

// ===== Aplikasi utama =====
class DashboardApp {
  constructor() {
    this.state = { tasks: [], notes: [], filter: 'all', editingId: null };
    this.el = {
      quote: document.getElementById('quote'), weather: document.getElementById('weather'),
      form: document.getElementById('task-form'), title: document.getElementById('f-title'),
      category: document.getElementById('f-category'), due: document.getElementById('f-due'),
      save: document.getElementById('btn-save'), cancel: document.getElementById('btn-cancel'),
      list: document.getElementById('task-list'), filters: document.querySelector('.filters'),
      pText: document.getElementById('progress-text'), pBar: document.getElementById('progress-bar'),
      noteForm: document.getElementById('note-form'), noteText: document.getElementById('n-text'),
      noteList: document.getElementById('note-list'), toast: document.getElementById('toast'),
      quoteBtn: document.getElementById('btn-quote')
    };
    this.toastTimer = null;
  }

  async init() {
    this.bindEvents();
    this.state.notes = this.load(STORAGE_KEYS.notes) ?? [];
    const savedTasks = this.load(STORAGE_KEYS.tasks);
    this.state.tasks = savedTasks ?? [];
    this.render();
    // Muat API secara paralel; kegagalan satu API tidak menghentikan yang lain
    await Promise.allSettled([
      this.loadQuote(), this.loadWeather(), savedTasks === null ? this.seedTasks() : Promise.resolve()
    ]);
  }

  // ----- localStorage -----
  load(key) {
    try {
      const raw = localStorage.getItem(key);
      return raw === null ? null : JSON.parse(raw).map((item) => new TaskItem(item));
    } catch { return null; }
  }
  save() {
    localStorage.setItem(STORAGE_KEYS.tasks, JSON.stringify(this.state.tasks));
    localStorage.setItem(STORAGE_KEYS.notes, JSON.stringify(this.state.notes));
  }

  // ----- Fetch API (async/await) -----
  async fetchJSON(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return response.json();
  }
  async loadQuote() {
    this.el.quote.innerHTML = '<span class="spinner" aria-hidden="true"></span> Memuat kutipan hari ini…';
    try {
      const { quote, author } = await this.fetchJSON(API_URLS.quote);
      this.el.quote.innerHTML = `“${escapeHTML(quote)}”<cite>${escapeHTML(author)}</cite>`;
    } catch {
      this.el.quote.textContent = 'Kutipan belum bisa dimuat. Periksa koneksi internet, lalu coba lagi.';
    }
  }
  async loadWeather() {
    try {
      const { current_weather: { temperature, windspeed, weathercode } } = await this.fetchJSON(API_URLS.weather);
      this.el.weather.innerHTML = `
        <div class="weather__temp">${Math.round(temperature)}°C</div>
        <p class="weather__desc">${WEATHER_CODES[weathercode] ?? 'Kondisi tidak diketahui'}</p>
        <div class="weather__row"><span>Angin ${windspeed} km/jam</span><span>Lampung Selatan</span></div>`;
    } catch {
      this.el.weather.innerHTML = '<p class="error">Cuaca belum bisa dimuat. Periksa koneksi internet.</p>';
    }
  }
  async seedTasks() {
    try {
      const todos = await this.fetchJSON(API_URLS.todos);
      const seeded = todos.map(({ title, completed }) => new TaskItem({ title, completed, category: 'Tugas', due: 'Tanpa tenggat' }));
      this.state.tasks = [...seeded];
      this.save();
      this.render();
      this.notify('5 tugas awal dimuat dari JSONPlaceholder');
    } catch {
      this.notify('Data awal tidak bisa dimuat. Tambahkan tugas secara manual.');
    }
  }

  // ----- CRUD tugas -----
  addOrUpdateTask({ title, category, due }) {
    const { editingId, tasks } = this.state;
    if (editingId) {
      this.state.tasks = tasks.map((task) => (task.id === editingId ? task.withChanges({ title, category, due }) : task));
      this.notify('Perubahan disimpan');
    } else {
      this.state.tasks = [new TaskItem({ title, category, due }), ...tasks];
      this.notify('Tugas ditambahkan');
    }
    this.resetForm();
    this.persistAndRender();
  }
  toggleTask(id) {
    this.state.tasks = this.state.tasks.map((task) => (task.id === id ? task.toggle() : task));
    this.persistAndRender();
  }
  deleteTask(id) {
    if (!confirm('Hapus item ini?')) return;
    this.state.tasks = this.state.tasks.filter((task) => task.id !== id);
    if (this.state.editingId === id) this.resetForm();
    this.persistAndRender();
    this.notify('Item dihapus');
  }
  startEdit(id) {
    const task = this.state.tasks.find((item) => item.id === id);
    if (!task) return;
    const { title, category, due } = task;
    this.state.editingId = id;
    Object.assign(this.el.title, { value: title });
    this.el.category.value = category;
    this.el.due.value = due;
    this.el.save.textContent = 'Simpan';
    this.el.cancel.hidden = false;
    this.el.title.focus();
  }
  resetForm() {
    this.state.editingId = null;
    this.el.form.reset();
    this.el.save.textContent = 'Tambah';
    this.el.cancel.hidden = true;
  }

  // ----- Catatan -----
  addNote(text) {
    this.state.notes = [new TaskItem({ title: text, category: 'Catatan' }), ...this.state.notes];
    this.persistAndRender();
    this.notify('Catatan disimpan');
  }
  deleteNote(id) {
    this.state.notes = this.state.notes.filter((note) => note.id !== id);
    this.persistAndRender();
  }

  // ----- Render (template literals) -----
  persistAndRender() { this.save(); this.render(); }
  getVisibleTasks() {
    const { tasks, filter } = this.state;
    if (filter === 'active') return tasks.filter(({ completed }) => !completed);
    if (filter === 'done') return tasks.filter(({ completed }) => completed);
    return tasks;
  }
  taskTemplate({ id, title, category, due, completed }) {
    return `
      <li class="item item--${category.toLowerCase()} ${completed ? 'is-done' : ''}">
        <input type="checkbox" data-action="toggle" data-id="${id}" ${completed ? 'checked' : ''} aria-label="Tandai selesai: ${escapeHTML(title)}">
        <div>
          <div class="item__title">${escapeHTML(title)}</div>
          <div class="item__meta">${category}${due ? ` · ${escapeHTML(due)}` : ''}</div>
        </div>
        <div class="actions">
          <button class="icon" data-action="edit" data-id="${id}" type="button">Edit</button>
          <button class="icon icon--danger" data-action="delete" data-id="${id}" type="button">Hapus</button>
        </div>
      </li>`;
  }
  render() {
    const visible = this.getVisibleTasks();
    this.el.list.innerHTML = visible.length
      ? visible.map((task) => this.taskTemplate(task)).join('')
      : '<li class="empty">Belum ada item di filter ini. Tambahkan jadwal kuliah atau tugas di atas.</li>';

    const { tasks, notes } = this.state;
    const done = tasks.filter(({ completed }) => completed).length;
    this.el.pText.textContent = `${done} dari ${tasks.length} selesai`;
    let percent = 0;
    if (tasks.length) percent = (done / tasks.length) * 100;
    this.el.pBar.style.width = `${percent}%`;

    this.el.noteList.innerHTML = notes.length
      ? notes.map(({ id, title }) => `
          <li class="note"><p>${escapeHTML(title)}</p>
            <button class="icon icon--danger" data-note="${id}" type="button">Hapus</button></li>`).join('')
      : '<li class="empty">Belum ada catatan.</li>';
  }

  notify(message) {
    this.el.toast.textContent = message;
    this.el.toast.hidden = false;
    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => { this.el.toast.hidden = true; }, 2500);
  }

  // ----- Event -----
  bindEvents() {
    this.el.form.addEventListener('submit', (event) => {
      event.preventDefault();
      const { title, category, due } = this.el;
      const trimmed = title.value.trim();
      if (!trimmed) return this.notify('Judul wajib diisi');
      this.addOrUpdateTask({ title: trimmed, category: category.value, due: due.value.trim() });
    });
    this.el.cancel.addEventListener('click', () => this.resetForm());
    this.el.quoteBtn.addEventListener('click', () => this.loadQuote());
    this.el.filters.addEventListener('click', ({ target }) => {
      const { filter } = target.dataset;
      if (!filter) return;
      this.state.filter = filter;
      this.el.filters.querySelectorAll('.chip').forEach((chip) => chip.classList.toggle('is-active', chip === target));
      this.render();
    });
    this.el.list.addEventListener('click', ({ target }) => {
      const { action, id } = target.dataset;
      if (action === 'toggle') this.toggleTask(id);
      if (action === 'edit') this.startEdit(id);
      if (action === 'delete') this.deleteTask(id);
    });
    this.el.noteForm.addEventListener('submit', (event) => {
      event.preventDefault();
      const text = this.el.noteText.value.trim();
      if (!text) return;
      this.addNote(text);
      this.el.noteForm.reset();
    });
    this.el.noteList.addEventListener('click', ({ target }) => {
      const { note } = target.dataset;
      if (note) this.deleteNote(note);
    });
  }
}

document.addEventListener('DOMContentLoaded', () => new DashboardApp().init());
