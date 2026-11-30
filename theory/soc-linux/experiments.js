/* Standalone teaching models. No device or network access. */
(() => {
  'use strict';

  const active = new WeakMap();
  const hex = (value, digits = 2) => '0x' + value.toString(16).toUpperCase().padStart(digits, '0');
  const select = (key, title, choices) => ({ key, title, choices });
  const frame = (title, text, heads, rows) => ({ title, text, heads, rows });

  const boots = {
    rk: [
      ['BootROM', 'Cortex-A55', 'ROM кристалла', 'ROM проверяет загрузочные заголовки Rockchip. В нашем образе область boot начинается в секторе 64.'],
      ['DDR init', 'Cortex-A55', 'SRAM', 'ROM помещает sdram-init.bin во внутреннюю память. Этот код настраивает внешнюю DDR.'],
      ['Barebox PBL', 'Cortex-A55, EL3', 'DDR', 'Точка входа SMARC передаёт встроенное дерево и подготавливает среду C.'],
      ['BL31 и BL32', 'Cortex-A55', 'выделенные области RAM', 'PBL подготавливает TF-A и OP-TEE. BL31 передаёт управление обычному миру.'],
      ['Barebox proper', 'Cortex-A55, EL2', 'DDR', 'Драйверы платы выбирают аппаратные накладки. Штатный скрипт ищет ядро сначала на SD, затем на eMMC.'],
      ['Linux', 'Cortex-A55', 'DDR', 'Ядро использует переданный DTB, монтирует rootfs и запускает systemd. BL31 и OP-TEE сохраняют свои функции.']
    ],
    z7: [
      ['BootROM', 'Cortex-A9 CPU0', 'ROM', 'В примере выбран SD boot. ROM находит BOOT.BIN и копирует FSBL в OCM.'],
      ['FSBL', 'Cortex-A9', 'OCM', 'ps7_init() применяет параметры платы из аппаратного проекта, включая MIO, clocks и DDR.'],
      ['Конфигурация PL', 'Cortex-A9 и PCAP', 'FSBL в OCM', 'В этом BOOT.BIN есть bitstream. FSBL передаёт конфигурацию в PL, затем подготавливает интерфейсы PS–PL.'],
      ['U-Boot', 'Cortex-A9', 'DDR', 'FSBL передаёт управление U-Boot. Теперь доступны чтение ядра и выбор дерева Linux.'],
      ['Linux', 'Cortex-A9', 'DDR', 'В ARM32 DTB передан физическим указателем в r2. Ядро создаёт собственные таблицы страниц и запускает PID 1.']
    ],
    mp: [
      ['PMU ROM', 'процессор PMU', 'ПЗУ PMU', 'Начальная последовательность питания и сброса освобождает CSU.'],
      ['CSU ROM', 'процессор CSU', 'ПЗУ CSU', 'Режим загрузки определяет источник. CSU помещает FSBL в OCM.'],
      ['PMUFW', 'процессор PMU', 'RAM PMU', 'В выбранном образе прошивка PMU загружена на раннем этапе. Она далее работает параллельно A53.'],
      ['FSBL', 'Cortex-A53', 'OCM', 'В примере FSBL исполняется на APU, выполняет psu_init(), обрабатывает разделы образа.'],
      ['TF-A BL31', 'Cortex-A53, EL3', 'выделенная память прошивки', 'Монитор готовит переход к следующей стадии и остаётся доступен для системных сервисов.'],
      ['U-Boot', 'Cortex-A53', 'DDR', 'Загрузчик подготавливает Linux и передаёт физический адрес DTB в x0.'],
      ['Linux', 'Cortex-A53', 'DDR', 'Код ядра управляет APU. Прошивка PMU обслуживает платформу в отдельном домене.']
    ]
  };

  function bootModel(v) {
    const stages = boots[v.soc];
    return stages.map((s, i) => frame(s[0], s[3], ['Этап', 'Исполнитель', 'Память', 'Состояние'],
      stages.map((r, j) => [r[0], r[1], r[2], j < i ? (r[0]==='PMUFW' || r[0]==='BL31 и BL32' || r[0]==='TF-A BL31' ? 'резидентная прошивка' : 'пройден') : j === i ? 'текущий' : 'впереди'])));
  }

  function mmuModel(v, tlb) {
    if (!/^(0x)?[0-9a-f]{1,8}$/i.test(v.va.trim())) throw Error('Введи 32-битный VA в шестнадцатеричном виде, например 0x40000024.');
    const va = parseInt(v.va, 16);
    const vpn = Math.floor(va / 4096);
    const offset = va % 4096;
    const key = v.asid + '/' + vpn;
    const tables = {
      A: { 262144: [0x18002000,'RW'], 397312: [0x1b004000,'RW'], 475136: [0x41200000,'R'] },
      B: { 262144: [0x19008000,'RW'], 466944: [0x1b004000,'RW'] }
    };
    const mapping = tables[v.asid][vpn];
    const cached = tlb.get(key);
    const frames = [];
    const heads = ['Контекст','VA страницы','Frame PA','Права'];
    const rows = Object.entries(tables).flatMap(([id,tab]) => Object.entries(tab).map(([n,m]) => [id,hex(Number(n)*4096,8),hex(m[0],8),m[1]]));
    const add = (title, msg) => frames.push(frame(title,msg,heads,rows));
    add('Инструкция CPU', 'Запрос '+v.access+' для VA '+hex(va,8)+', ASID '+v.asid+'. Таблица ниже — заданные учебные отображения.');
    add('Разбор VA', 'При странице 4 КиБ VPN = '+hex(vpn)+', offset = '+hex(offset,3)+'. Младшие 12 бит сохраняются.');
    add(cached ? 'TLB hit' : 'TLB miss', cached ? 'Перевод для этой пары ASID и VPN уже есть в TLB. Используются сохранённые права.' : 'Подходящей записи в TLB ещё нет. MMU начинает аппаратный обход таблицы текущего пространства.');
    if (!mapping) {
      add('Translation fault','Дескриптор отсутствует. Управление получает ядро. В этой модели для запроса нет VMA, обработка завершается ошибкой доступа.');
    } else {
      if (!cached) add('Обход таблицы', 'Листовой дескриптор задаёт frame '+hex(mapping[0],8)+' и права '+mapping[1]+'.');
      if (v.access === 'W' && mapping[1] === 'R') add('Permission fault','Запись запрещена текущими правами. До MMIO-регистра транзакция записи не дошла.');
      else {
        add('Обращение разрешено','PA = '+hex(mapping[0],8)+' + '+hex(offset,3)+' = '+hex(mapping[0]+offset,8)+'. Следующий доступ к той же странице может попасть в TLB.'+(mapping[0]===0x41200000 ? ' Таблицы разрешили трансляцию. Декодер AXI и реализованные смещения IP проверяются отдельно.' : ''));
        frames.at(-1).effect = () => tlb.set(key,mapping);
      }
    }
    return frames;
  }

  function axiModel(v) {
    const addrStart = v.order === 'w' ? 2 : 0;
    const dataStart = v.order === 'aw' ? 2 : 0;
    const pause=Number(v.pause);
    const seen=[];
    const fs=[];
    let aw=false,w=false,writes=0,bTicks=0;
    for(let t=0;t<12;t++){
      const bValid=aw && w;
      const av=!aw && t>=addrStart, ar=!aw;
      const wv=!w && t>=dataStart, wr=!w;
      const br=bValid && bTicks>=pause;
      const msg=[];
      if(av && ar){aw=true;msg.push('принят AW');}
      if(wv && wr){w=true;msg.push('приняты WDATA и WSTRB');}
      if(aw && w && !writes){writes++;msg.push('одно обновление SCRATCH');}
      if(bValid){bTicks++;msg.push(br?'принят B/OKAY':'ответ удерживается при BREADY=0');}
      seen.push([t,Number(av)+'/'+Number(ar),Number(wv)+'/'+Number(wr),Number(bValid)+'/'+Number(br),writes,msg.join(', ')||'ожидание данных']);
      fs.push(frame('Фронт '+t,'Показаны VALID/READY до фронта и число изменений регистра после него. Данные одного запроса сохраняются до приёма; AW и W имеют отдельную память состояния.',
        ['Фронт','AW V/R','W V/R','B V/R','Записей','Событие'],seen.slice()));
      if(br)break;
    }
    return fs;
  }

  function cacheModel(v) {
    const adjacent=v.place==='one', addr=[0x1000,adjacent?0x1004:0x1020];
    const state=['I','I']; let invalidations=0;
    const fs=[];
    const ops=[[0,'read'],[1,'read'],[0,'write'],[1,'write'],[0,'write'],[1,'write']];
    for(const [n,op] of ops){
      const other=1-n;
      let event;
      if(op==='read'){
        const peer=adjacent && state[other]!=='I';
        state[n]=peer?'S':'E'; if(peer)state[other]='S';
        event=peer?'snoop обнаружил копию, общий доступ S/S':'получена чистая исключительная строка E';
      } else {
        const peer=adjacent && state[other]!=='I';
        if(peer){state[other]='I';invalidations++;}
        state[n]='M';
        event=peer?'получено владение для записи; копия соседа инвалидирована':'запись с локальным владением';
      }
      fs.push(frame('CPU'+n+' · '+(op==='read'?'чтение':'запись')+' '+hex(addr[n]),event+'. Пример MESI, 32 байта в строке. Сумма инвалидаций: '+invalidations+'.',
        ['Ядро','Адрес слова','Начало строки','Set (256 наборов)','Состояние'],addr.map((a,i)=>['CPU'+i,hex(a),hex(a-a%32),Math.floor(a/32)%256,state[i]])));
    }
    return fs;
  }

  function threadsModel(v) {
    const fs=[];
    function add(title,text,values){fs.push(frame(title,text,['Переменная','Наблюдаемое значение'],values));}
    if(v.algorithm==='lost'||v.algorithm==='cas'){
      let count=0,a,b;
      const snapshot=(title,text)=>add(title,text,[['Общий атомарный counter',count],['Локальный expected A',a??'—'],['Локальный expected B',b??'—']]);
      snapshot('Начало','Два ядра должны увеличить один счётчик по одному разу.');
      a=count;snapshot('A читает','A запоминает текущее значение.');
      b=count;snapshot('B читает','B запоминает то же значение до записи A.');
      count=a+1;snapshot('A публикует',v.algorithm==='cas'?'CAS A успешен.':'A записывает результат через atomic_store.');
      if(v.algorithm==='cas'){
        b=count;snapshot('CAS B неуспешен','Старый expected отличался от counter. CAS обновил локальный expected B.');
        count=b+1;snapshot('B повторяет CAS','Пересчитанное новое значение опубликовано. Оба инкремента учтены.');
      } else {count=b+1;snapshot('B публикует','Взято старое локальное значение B. Отдельные атомарные load/store допустимы, но вместе теряют обновление.');}
    } else {
      const ordered=v.algorithm==='release';
      const snapshot=(title,text,payload,flag)=>add(title,text,[['payload, видимый потребителю',payload],['ready, видимый потребителю',flag]]);
      snapshot('Исходное состояние','Два атомарных объекта в обычной общей RAM. Один производитель, один потребитель и одна публикация.',0,0);
      snapshot('Производитель готовит payload','В программе производителя store(payload,42) идёт до store(ready,1).',0,0);
      if(!ordered){
        snapshot('Потребитель увидел ready','Учебный допустимый результат relaxed-операций на разных адресах. Межпоточной связи synchronizes-with ещё нет.',0,1);
        snapshot('Потребитель читает payload','В этом расписании возвращается 0. Реальная машина может также вернуть 42.',0,1);
        snapshot('Данные видимы позже','Запоздалая видимость уже не исправляет прочитанный результат.',42,1);
      } else {
        snapshot('Release-публикация','Производитель выполняет store-release флага.',42,1);
        snapshot('Acquire-чтение','Если load-acquire прочитал опубликованную единицу, предшествующая запись payload видна последующему чтению.',42,1);
      }
    }
    return fs;
  }

  function dmaModel(v) {
    const rx=v.dir==='rx', bytes=Number(v.bytes);
    const rows=(owner,event,obs)=>[['Владелец streaming-буфера',owner],['Направление DMA API',rx?'DMA_FROM_DEVICE':'DMA_TO_DEVICE'],['Полезных байтов',bytes],['Ответственные за данные',obs],['Действие',event]];
    const heads=['Свойство','Значение'];
    return [
      frame('Подготовка в Linux','Упрощённый один буфер в DDR и некогерентный путь HP на XC7Z100.',heads,rows('CPU',rx?'зарезервировать буфер RX':'заполнить отсчёты TX','драйвер')),
      frame('Передать владение устройству','dma_map_single() получает адрес для этого DMA-мастера. Драйвер проверяет dma_mapping_error().',heads,rows('устройство','сохранить dma_addr_t','DMA API управляет видимостью кэша')),
      frame('Опубликовать описание','Вариант с когерентным кольцом дескрипторов: сначала адрес и длина, затем dma_wmb() перед флагом готовности. Регистры запуска обслуживает драйвер.',heads,rows('устройство','опубликовать запрос','дескриптор и буфер имеют разные роли')),
      frame('Передать полезные данные','В модели 64-битного порта требуется '+Math.ceil(bytes/8)+' полезных beat. Реальные burst и паузы меняют длительность.',heads,rows('устройство',rx?'PL → DMA → DDR по HP0':'DDR → DMA → PL по HP1','контроллер DMA')),
      frame('Завершение и IRQ','Обработчик проверяет статус и фактическое завершение данного запроса.',heads,rows('до синхронизации CPU ждёт','обработать подтверждённый IRQ','контроллер и драйвер')),
      frame('CPU снова владеет буфером','Для сохранённого streaming mapping вызывается dma_sync_single_for_cpu() перед доступом CPU.',heads,rows('CPU',rx?'прочитать и проверить отсчёты':'переиспользовать место для следующего TX','программа после передачи драйвером')),
      frame('Следующий оборот','При повторном использовании mapping драйвер выполняет dma_sync_single_for_device(). При остановке и завершении запросов mapping освобождают через dma_unmap_single().',heads,rows('устройство при повторном запуске','передать следующий блок','драйвер')),
    ];
  }

  const modes = {
    boot:{title:'Загрузка SoC',opts:[select('soc','Платформа',[['rk','Diasom RK3568'],['z7','Zynq-7000'],['mp','Zynq UltraScale+ MPSoC']])],build:bootModel},
    mmu:{title:'MMU, PTE и TLB',opts:[select('asid','ASID',[['A','Процесс A'],['B','Процесс B']]),{key:'va',title:'VA в hex',value:'0x40000024'},select('access','Доступ',[['R','Чтение'],['W','Запись']])],build:mmuModel},
    axi:{title:'AXI4-Lite и backpressure',opts:[select('order','Первым приходит',[['aw','AW'],['w','W'],['both','AW и W вместе']]),select('pause','Фронтов удержания B',[['0','0'],['1','1'],['3','3']])],build:axiModel},
    cache:{title:'Кэш и когерентность',opts:[select('place','Счётчики ядер',[['one','В одной строке'],['two','В двух строках']])],build:cacheModel},
    threads:{title:'Потоки и порядок памяти',opts:[select('algorithm','Сценарий',[['lost','Два atomic load/store'],['cas','CAS с повтором'],['relaxed','Публикация relaxed'],['release','Публикация release/acquire']])],build:threadsModel},
    dma:{title:'DMA и владение буфером',opts:[select('dir','Направление',[['rx','RX от PL'],['tx','TX к PL']]),select('bytes','Размер блока',[['256','256 байт'],['4096','4 КиБ'],['65536','64 КиБ']])],build:dmaModel}
  };

  function element(tag,text,cls) {
    const e=document.createElement(tag);
    if(text!==undefined)e.textContent=String(text);
    if(cls)e.className=cls;
    return e;
  }

  window.initExperiments=function(container) {
    if(!container)throw Error('Требуется DOM-контейнер');
    active.get(container)?.();
    const box=element('section',undefined,'socx');
    const style=element('style',
      '.socx{max-width:100%;margin:1em 0}.socx label{display:inline-grid;gap:.2em;margin:0 .6em .6em 0;font-weight:600}.socx select,.socx input,.socx button{font:inherit;padding:.3em .5em}.socx button{margin:0 .45em .5em 0;cursor:pointer}.socx button:disabled{cursor:default;opacity:.55}.socx .socx-panel{border:1px solid #87a59e;border-radius:.4rem;padding:.8em;margin:.5em 0;overflow-x:auto}.socx table{border-collapse:collapse;width:100%;margin:.65em 0}.socx th,.socx td{border-bottom:1px solid #9caca9;text-align:left;padding:.4em .5em}.socx tr[data-current]{font-weight:bold}.socx output{display:block;min-height:1.5em}.socx input{width:12em}');
    style.append(`
      .socx .socx-trail:not([hidden]){display:flex;flex-wrap:wrap;align-items:center;gap:.4em .15em;list-style:none;padding:0;margin:.45em 0 .8em;font-size:.88em;line-height:1.35}
      .socx .socx-trail li{display:inline-flex;align-items:center;gap:.2em;max-width:100%;min-width:0;margin:0}
      .socx .socx-step{min-width:0;overflow-wrap:anywhere;padding:.3em .55em;border:1px solid #9bb4ae;border-radius:.3em;background:#edf3ef;color:#25443e}
      .socx [aria-current=step] .socx-step{background:#075f60;border-color:#075f60;color:white;font-weight:700}
      .socx .socx-arrow{color:#52646c}
    `);
    box.append(style);
    const picker=element('select');
    picker.append(new Option('Выбери эксперимент',''));
    for(const [k,m] of Object.entries(modes))picker.append(new Option(m.title,k));
    const label=element('label','Модель');label.append(picker);box.append(label);
    const controls=element('div'), actions=element('div'), panel=element('div',undefined,'socx-panel');
    panel.setAttribute('aria-live','polite');
    const next=element('button','Шаг'),reset=element('button','Сначала'),play=element('button','Проиграть');
    for(const b of [next,reset,play])b.type='button';
    actions.append(next,reset,play);
    const trail=element('ol',undefined,'socx-trail');
    trail.setAttribute('role','list');
    trail.setAttribute('aria-label','Последовательность выполненных шагов');
    trail.hidden=true;
    box.append(controls,actions,trail,panel);container.append(box);
    let frames=[],stepIndex=-1,timer=null,values={};
    const tlb=new Map();
    function stop(){if(timer!==null)clearInterval(timer);timer=null;play.textContent='Проиграть';}
    function restart(clearTLB) {
      stop(); stepIndex=-1;
      trail.hidden=true;trail.replaceChildren();
      if(clearTLB)tlb.clear();
      const mode=modes[picker.value];
      try{frames=mode?mode.build(values,tlb):[];}
      catch(e){frames=[]; panel.replaceChildren(element('p',e.message));next.disabled=play.disabled=true;return;}
      show();
    }
    function show(){
      const current=frames[stepIndex];
      const end=frames.length>0 && stepIndex===frames.length-1;
      next.textContent=end && picker.value==='mmu'?'Повторить доступ':'Шаг';
      next.disabled=!frames.length || (end && picker.value!=='mmu');
      play.disabled=!frames.length || end;reset.disabled=!picker.value;
      if(!current){panel.replaceChildren(element('p',frames.length?'Параметры готовы. Нажми «Шаг», чтобы начать.':'Выбери одну из шести моделей.'));return;}
      const item=element('li');
      item.setAttribute('aria-current','step');
      if(stepIndex>0){
        trail.lastElementChild.removeAttribute('aria-current');
        const arrow=element('span','→','socx-arrow');
        arrow.setAttribute('aria-hidden','true');
        item.append(arrow);
      }
      item.append(element('span',current.title,'socx-step'));
      trail.append(item);trail.hidden=false;
      const headline=element('strong',(stepIndex+1)+' / '+frames.length+' · '+current.title);
      const table=element('table'),head=element('thead'),tr=element('tr'),body=element('tbody');
      current.heads.forEach(v=>{const th=element('th',v);th.scope='col';tr.append(th);});
      head.append(tr);
      for(const row of current.rows){
        const r=element('tr');
        if(row.at(-1)==='текущий')r.dataset.current='1';
        row.forEach(v=>r.append(element('td',v)));
        body.append(r);
      }
      table.append(head,body);panel.replaceChildren(headline,element('p',current.text),table);
    }
    function advance(){
      if(stepIndex===frames.length-1 && picker.value==='mmu'){restart(false);return;}
      if(stepIndex>=frames.length-1)return;
      stepIndex++;
      if(frames[stepIndex].effect)frames[stepIndex].effect();
      if(stepIndex===frames.length-1)stop();
      show();
    }
    next.onclick=advance; reset.onclick=()=>restart(true);
    play.onclick=()=>{
      if(timer!==null){stop();return;}
      advance();
      if(stepIndex<frames.length-1){
        play.textContent='Пауза';
        timer=setInterval(()=>{if(!box.isConnected){stop();return;}advance();},1200);
      }
    };
    picker.onchange=()=>{
      controls.replaceChildren();values={};tlb.clear();
      for(const spec of modes[picker.value]?.opts??[]){
        let input;
        if(spec.choices){
          input=element('select');
          for(const [val,desc] of spec.choices)input.append(new Option(desc,val));
        }else{input=element('input');input.type='text';input.value=spec.value;}
        values[spec.key]=input.value;
        input.addEventListener(spec.choices?'change':'input',()=>{values[spec.key]=input.value;restart(false);});
        const l=element('label',spec.title);l.append(input);controls.append(l);
      }
      restart(true);
    };
    restart(true);
    const dispose=()=>{stop();box.remove();active.delete(container);};
    active.set(container,dispose);return dispose;
  };
})();
