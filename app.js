const STORAGE_KEY = 'finan_as_data_v1';

const monthPicker = document.querySelector('#monthPicker');
const entryForm = document.querySelector('#entryForm');
const goalForm = document.querySelector('#goalForm');
const entriesList = document.querySelector('#entriesList');
const goalsList = document.querySelector('#goalsList');
const totalIncomeEl = document.querySelector('#totalIncome');
const totalExpenseEl = document.querySelector('#totalExpense');
const balanceEl = document.querySelector('#balance');

const entryTemplate = document.querySelector('#entryTemplate');
const goalTemplate = document.querySelector('#goalTemplate');

const currencyFormat = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL',
});

const currentMonth = new Date().toISOString().slice(0, 7);
let state = loadState();

if (!state.activeMonth) {
  state.activeMonth = currentMonth;
}

monthPicker.value = state.activeMonth;
render();

monthPicker.addEventListener('change', (event) => {
  state.activeMonth = event.target.value;
  persistState();
  render();
});

entryForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const type = document.querySelector('#entryType').value;
  const description = document.querySelector('#entryDescription').value.trim();
  const amount = Number(document.querySelector('#entryAmount').value);

  if (!description || amount <= 0) {
    return;
  }

  const entry = {
    id: crypto.randomUUID(),
    month: state.activeMonth,
    type,
    description,
    amount,
  };

  state.entries.push(entry);
  entryForm.reset();
  persistState();
  render();
});

goalForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const name = document.querySelector('#goalName').value.trim();
  const target = Number(document.querySelector('#goalTarget').value);

  if (!name || target <= 0) {
    return;
  }

  const goal = {
    id: crypto.randomUUID(),
    month: state.activeMonth,
    name,
    target,
  };

  state.goals.push(goal);
  goalForm.reset();
  persistState();
  render();
});

function loadState() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) {
    return {
      activeMonth: '',
      entries: [],
      goals: [],
    };
  }

  try {
    const parsed = JSON.parse(raw);
    return {
      activeMonth: parsed.activeMonth ?? '',
      entries: Array.isArray(parsed.entries) ? parsed.entries : [],
      goals: Array.isArray(parsed.goals) ? parsed.goals : [],
    };
  } catch {
    return {
      activeMonth: '',
      entries: [],
      goals: [],
    };
  }
}

function persistState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function entriesForActiveMonth() {
  return state.entries.filter((entry) => entry.month === state.activeMonth);
}

function goalsForActiveMonth() {
  return state.goals.filter((goal) => goal.month === state.activeMonth);
}

function render() {
  const entries = entriesForActiveMonth();
  const goals = goalsForActiveMonth();

  const income = entries
    .filter((entry) => entry.type === 'income')
    .reduce((sum, entry) => sum + entry.amount, 0);

  const expense = entries
    .filter((entry) => entry.type === 'expense')
    .reduce((sum, entry) => sum + entry.amount, 0);

  const balance = income - expense;

  totalIncomeEl.textContent = currencyFormat.format(income);
  totalExpenseEl.textContent = currencyFormat.format(expense);
  balanceEl.textContent = currencyFormat.format(balance);
  balanceEl.style.color = balance >= 0 ? 'var(--income)' : 'var(--expense)';

  entriesList.innerHTML = '';
  if (entries.length === 0) {
    entriesList.innerHTML = '<li>Nenhum lançamento neste mês.</li>';
  } else {
    entries.forEach((entry) => {
      const node = entryTemplate.content.firstElementChild.cloneNode(true);
      node.querySelector('.entry-description').textContent = entry.description;
      node.querySelector('.entry-type').textContent = entry.type === 'income' ? 'Receita' : 'Despesa';

      const amountEl = node.querySelector('.entry-amount');
      amountEl.textContent = currencyFormat.format(entry.amount);
      amountEl.dataset.kind = entry.type;

      node.querySelector('button').addEventListener('click', () => {
        state.entries = state.entries.filter((item) => item.id !== entry.id);
        persistState();
        render();
      });

      entriesList.append(node);
    });
  }

  goalsList.innerHTML = '';
  if (goals.length === 0) {
    goalsList.innerHTML = '<li>Nenhuma meta cadastrada neste mês.</li>';
  } else {
    goals.forEach((goal) => {
      const node = goalTemplate.content.firstElementChild.cloneNode(true);
      const progress = goal.target === 0 ? 0 : Math.min((Math.max(balance, 0) / goal.target) * 100, 100);

      node.querySelector('.goal-name').textContent = goal.name;
      node.querySelector('.goal-progress-text').textContent = `${currencyFormat.format(
        Math.max(balance, 0)
      )} de ${currencyFormat.format(goal.target)} (${progress.toFixed(1)}%)`;

      const bar = node.querySelector('.goal-progress');
      bar.setAttribute('aria-valuenow', String(progress.toFixed(1)));
      node.querySelector('.goal-progress-fill').style.width = `${progress}%`;

      node.querySelector('button').addEventListener('click', () => {
        state.goals = state.goals.filter((item) => item.id !== goal.id);
        persistState();
        render();
      });

      goalsList.append(node);
    });
  }
}
