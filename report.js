const dateFormat = new Intl.DateTimeFormat('sv-SE', {
  timeZone: 'Asia/Shanghai', dateStyle: 'short', timeStyle: 'short', hourCycle: 'h23',
});
const colors = ['#e7e5d7', '#b6c9aa', '#7fa283', '#507b62', '#274d3c'];
const number = new Intl.NumberFormat('zh-CN');
const byId = id => document.getElementById(id);

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function normalize(input) {
  if (!Array.isArray(input) || !input.length) throw Error('JSON 应包含至少一条消息。');
  const messages = input.map((row, index) => {
    const timestamp = row?.timestamp;
    const parsed = typeof timestamp === 'string' && /(?:Z|[+-]\d{2}:\d{2})$/.test(timestamp)
      ? Date.parse(timestamp) : NaN;
    if (!Number.isFinite(parsed) || typeof row.sender !== 'string' || !row.sender.trim()) {
      throw Error(`第 ${index + 1} 条消息需要带时区的时间和发送者名称。`);
    }
    const local = dateFormat.format(parsed);
    return {
      day: local.slice(0, 10), hour: Number(local.slice(11, 13)),
      sender: row.sender.trim(), type: row.type ?? 'text',
      text: typeof row.text === 'string' ? row.text : '',
      duration: Number.isFinite(row.durationSeconds) && row.durationSeconds >= 0
        ? row.durationSeconds : null,
    };
  });
  if (new Set(messages.map(row => row.sender)).size > 2) throw Error('请选择一段双人会话。');
  return messages;
}

function demo() {
  const rows = [];
  let seed = 4096;
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 2 ** 32;
  }
  for (let day = 0; day < 365; day++) {
    const date = new Date(Date.UTC(2025, 0, day + 1)).toISOString().slice(0, 10);
    const count = random() < .14 ? 0 : Math.round(random() ** 1.7 * (20 + day / 4));
    for (let index = 0; index < count; index++) {
      const hour = random() < .65 ? 19 + Math.floor(random() * 5) : 7 + Math.floor(random() * 12);
      rows.push({
        timestamp: `${date}T${String(hour).padStart(2, '0')}:00:00+08:00`,
        sender: random() < .49 ? '阿青' : '小满',
        type: random() < .08 ? 'voice' : random() < .02 ? 'call' : 'text',
        durationSeconds: 12 + Math.round(random() * 190),
        text: random() < day / 1450 ? '宝宝，今天过得怎么样' : hour < 10 ? '早安' : hour > 21 ? '晚安' : '到家啦',
      });
    }
  }
  return rows;
}

function renderParticipants(senders, isDemo) {
  const participants = senders.map((sender, index) => {
    const entry = node('span', undefined, 'participant');
    const avatar = node('span', undefined, 'avatar');
    avatar.setAttribute('aria-hidden', 'true');
    if (isDemo) {
      const image = node('img');
      image.src = index === 0 ? './assets/avatar-a.png' : './assets/avatar-b.png';
      image.alt = '';
      avatar.append(image);
    } else {
      avatar.textContent = Array.from(sender)[0];
    }
    entry.append(avatar, node('span', sender, 'participant-name'));
    return entry;
  });
  byId('participants').replaceChildren(...participants);
}

let messages;
let daily;

function render(input, isDemo) {
  messages = normalize(input);
  daily = new Map();
  const hours = Array(24).fill(0);
  const durations = { voice: [], call: [] };
  for (const row of messages) {
    daily.set(row.day, (daily.get(row.day) ?? 0) + 1);
    hours[row.hour]++;
    if ((row.type === 'voice' || row.type === 'call') && row.duration !== null) durations[row.type].push(row.duration);
  }
  const dates = [...daily.keys()].sort();
  const years = [...new Set(dates.map(date => date.slice(0, 4)))];
  byId('edition').textContent = isDemo ? '虚构数据 · 示例年鉴' : '我的聊天年鉴';
  const senders = isDemo ? ['阿青', '小满'] : [...new Set(messages.map(row => row.sender))];
  renderParticipants(senders, isDemo);
  byId('range').textContent = `${dates[0]} 至 ${dates.at(-1)}`;
  byId('year').replaceChildren(...years.map(year => node('option', year)));
  byId('year').value = years.at(-1);
  const durationLabel = values => values.length
    ? `${number.format(Math.round(values.reduce((sum, seconds) => sum + seconds, 0) / 60))} 分钟` : '无时长';
  byId('metrics').replaceChildren(...[
    ['消息总数', number.format(messages.length)], ['有消息的天数', number.format(dates.length)],
    ['已记录语音时长', durationLabel(durations.voice)], ['已记录通话时长', durationLabel(durations.call)],
  ].map(([label, value]) => {
    const item = node('div', undefined, 'metric');
    item.append(node('strong', value), node('span', label));
    return item;
  }));
  const maxHour = Math.max(...hours);
  byId('hours').replaceChildren(...hours.map((count, hour) => {
    const bar = node('div', undefined, 'hour');
    const fill = node('i');
    fill.style.height = `${count / maxHour * 100}%`;
    bar.title = `${hour}:00 · ${count} 条`;
    bar.setAttribute('role', 'img');
    bar.setAttribute('aria-label', bar.title);
    bar.append(fill, node('span', hour % 3 === 0 ? String(hour).padStart(2, '0') : ' '));
    return bar;
  }));
  byId('moments').replaceChildren(...[...daily].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, 5).map(([day, count]) => node('li', `${day} · ${number.format(count)} 条消息`)));
  calendar();
  words();
}

function calendar() {
  const year = Number(byId('year').value);
  const start = Date.UTC(year, 0, 1);
  const end = Date.UTC(year + 1, 0, 1);
  const offset = (new Date(start).getUTCDay() + 6) % 7;
  const grid = node('div', undefined, 'days');
  const months = node('div', undefined, 'months');
  const max = Math.max(...[...daily].filter(([date]) => date.startsWith(String(year))).map(([, n]) => n));
  byId('day-detail').textContent = `${year} 年 · 选一天查看消息数。`;
  for (let index = 0; index < offset; index++) grid.append(node('span'));
  let index = offset;
  for (let time = start; time < end; time += 86400000) {
    const date = new Date(time);
    const day = date.toISOString().slice(0, 10);
    const count = daily.get(day) ?? 0;
    if (date.getUTCDate() === 1) {
      const month = node('span', `${date.getUTCMonth() + 1}月`);
      month.style.gridColumn = String(Math.floor(index / 7) + 1);
      months.append(month);
    }
    const cell = node('button');
    cell.title = `${day} · ${count} 条消息`;
    cell.setAttribute('aria-label', cell.title);
    cell.style.background = colors[count ? Math.ceil(count / max * 4) : 0];
    cell.addEventListener('click', () => { byId('day-detail').textContent = cell.title; });
    grid.append(cell);
    index++;
  }
  months.style.gridTemplateColumns = `repeat(${Math.ceil(index / 7)}, minmax(0, 1fr))`;
  byId('calendar').replaceChildren(months, grid);
}

function words() {
  const terms = [...new Set(byId('words').value.split(/[,，]/).map(term => term.trim()).filter(Boolean))];
  if (!terms.length) {
    byId('words-chart').replaceChildren(node('p', '输入一个称呼或常说的话来查看结果。'));
    return;
  }
  const months = [...new Set([...daily.keys()].map(day => day.slice(0, 7)))].sort();
  const counts = new Map(months.map(month => [month, Array(terms.length).fill(0)]));
  for (const message of messages) {
    if (message.type !== 'text') continue;
    const monthCounts = counts.get(message.day.slice(0, 7));
    terms.forEach((term, index) => { if (message.text.includes(term)) monthCounts[index]++; });
  }
  const list = node('ul', undefined, 'word-grid');
  for (const [month, values] of counts) {
    const item = node('li');
    item.append(node('strong', month), ...values.map((count, index) => node('span', `${terms[index]} · ${count} 条`)));
    list.append(item);
  }
  byId('words-chart').replaceChildren(list);
}

if (typeof document !== 'undefined') {
  let request = 0;
  byId('file').addEventListener('change', async event => {
    const file = event.target.files[0];
    if (!file) return;
    event.target.value = '';
    const current = ++request;
    try {
      const content = await file.text();
      if (current !== request) return;
      render(JSON.parse(content.replace(/^\uFEFF/, '')), false);
      byId('status').textContent = `已导入 ${number.format(messages.length)} 条消息。`;
    } catch (error) {
      if (current === request) byId('status').textContent = error instanceof SyntaxError ? '文件不是有效的 JSON，请参考样例。' : error.message;
    }
  });
  byId('demo').addEventListener('click', () => {
    request++;
    byId('status').textContent = '';
    render(demo(), true);
  });
  byId('print').addEventListener('click', () => window.print());
  byId('year').addEventListener('change', calendar);
  byId('words-form').addEventListener('submit', event => { event.preventDefault(); words(); });
  render(demo(), true);
}
if (typeof module !== 'undefined') module.exports = { normalize, demo };
