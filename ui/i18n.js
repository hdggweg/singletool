/* Lightweight 9-language i18n engine for singletool (zero external deps). */
(function () {
  const LANGUAGES = [
    { code: 'zh-CN', name: '简体中文' },
    { code: 'zh-TW', name: '繁體中文' },
    { code: 'ko', name: '한국어' },
    { code: 'ja', name: '日本語' },
    { code: 'en', name: 'English' },
    { code: 'fr', name: 'Français' },
    { code: 'es', name: 'Español' },
    { code: 'de', name: 'Deutsch' },
    { code: 'pt', name: 'Português' },
  ];

  // Keys are exact Simplified Chinese UI strings from index.html / app.js / backend_api.py.
  const DICTS = {
    'zh-CN': {},
    'zh-TW': {
      '系统工具': '系統工具', '网络工具': '網路工具', '图片工具': '圖片工具', '时间工具': '時間工具', '日常工具': '日常工具',
      '定时关机': '定時關機', '性能负载': '效能負載', '快捷键查询': '快捷鍵查詢', 'Hosts 管理': 'Hosts 管理',
      '网络测速': '網路測速', '网络信息': '網路資訊', '网络诊断': '網路診斷', '图片工具箱': '圖片工具箱',
      '二维码工具': 'QR Code 工具', '随机抽奖': '隨機抽獎',
      '玻璃磨砂': '玻璃磨砂', '暗夜磨砂': '暗夜磨砂', '极简白': '極簡白', '暖米白': '暖米白', '青瓷绿': '青瓷綠', '雾霭蓝': '霧靄藍', '静谧黑': '靜謐黑',
      '最近访问': '最近存取', '清空': '清空', '界面配色': '介面配色', '语言': '語言', '☰ 工具': '☰ 工具',
      '搜索工具…': '搜尋工具…', '打开工具后会显示在这里': '開啟工具後會顯示在這裡',
      '没有匹配的工具，换个关键词或按 Esc 清空': '沒有符合的工具，請換個關鍵字或按 Esc 清空',
      '动态时钟': '動態時鐘', '世界时钟': '世界時鐘', '秒表': '碼錶', '倒计时': '倒數計時', '番茄钟': '番茄鐘',
      '名单抽奖': '名單抽獎', '数字抽奖': '數字抽獎', '轮盘抽奖': '輪盤抽獎',
      '立即校时': '立即校時', '开始': '開始', '暂停': '暫停', '重置': '重設', '分段': '分段', '复制': '複製',
      '开始测速': '開始測速', '停止': '停止', '刷新': '重新整理', '保存': '儲存', '恢复默认': '還原預設',
      '暂停监控': '暫停監控', '继续监控': '繼續監控', '复制配置': '複製設定', 'CPU 负载': 'CPU 負載',
      'RAM 内存': 'RAM 記憶體', '温度监测': '溫度監測', '显卡负载': '顯示卡負載', '实时吞吐': '即時吞吐量',
      '实时负载趋势（最近 60 次采样）': '即時負載趨勢（最近 60 次取樣）',
      '查看本地或世界各地的时间。': '檢視本地或世界各地的時間。',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': '即時監測 CPU、記憶體、顯示卡、磁碟、網路速率與高佔用程序。',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': '支援名單抽獎、數字抽獎或自訂比例輪盤抽獎。',
      '全屏舞台 · F11': '全螢幕舞台 · F11', '生成二维码': '產生 QR Code', '识别图片': '辨識圖片',
      '选择图片': '選擇圖片', '开始处理': '開始處理', '打开输出目录': '開啟輸出目錄',
      '按时间或倒计时安排关机，交给 Windows 定时执行。': '依時間或倒數計時安排關機，交由系統定時執行。',
      '查看、筛选并复制常用 Windows 11 默认快捷键。': '檢視、篩選並複製常用 Windows 11 預設快捷鍵。',
      '编辑、校验、备份并安全写入系统 Hosts 文件。': '編輯、驗證、備份並安全寫入系統 Hosts 檔案。',
      '测试下载、上传速率与 HTTP 往返延迟。': '測試下載、上傳速率與 HTTP 往返延遲。',
      '查看本地网卡参数与公网 IP 归属地。': '檢視本地網卡參數與公網 IP 歸屬地。',
      '对域名或 IP 执行 Ping、DNS 解析与 TCP 端口检测。': '對網域或 IP 執行 Ping、DNS 解析與 TCP 連接埠檢測。',
      '批量转换格式、压缩与保持比例缩放，保留源文件。': '批次轉換格式、壓縮與等比縮放，保留原始檔案。',
      '本地生成或识别二维码，全程离线安全。': '本地產生或辨識 QR Code，全程離線安全。',
    },
    'ko': {
      '系统工具': '시스템 도구', '网络工具': '네트워크 도구', '图片工具': '이미지 도구', '时间工具': '시간 도구', '日常工具': '일상 도구',
      '定时关机': '예약 종료', '性能负载': '성능 모니터', '快捷键查询': '단축키 검색', 'Hosts 管理': 'Hosts 관리',
      '网络测速': '속도 테스트', '网络信息': '네트워크 정보', '网络诊断': '네트워크 진단', '图片工具箱': '이미지 도구함',
      '二维码工具': 'QR 코드 도구', '随机抽奖': '랜덤 추첨',
      '玻璃磨砂': '프로스트 글래스', '暗夜磨砂': '다크 글래스', '极简白': '미니멀 화이트', '暖米白': '웜 아이보리', '青瓷绿': '셀라돈 그린', '雾霭蓝': '미스트 블루', '静谧黑': '딥 블랙',
      '最近访问': '최근 사용', '清空': '지우기', '界面配色': '테마', '语言': '언어', '☰ 工具': '☰ 도구',
      '搜索工具…': '도구 검색…', '打开工具后会显示在这里': '사용한 도구가 여기에 표시됩니다',
      '没有匹配的工具，换个关键词或按 Esc 清空': '일치하는 도구가 없습니다 (Esc로 지우기)',
      '动态时钟': '아날로그 시계', '世界时钟': '세계 시계', '秒表': '스톱워치', '倒计时': '타이머', '番茄钟': '뽀모도로',
      '名单抽奖': '명단 추첨', '数字抽奖': '숫자 추첨', '轮盘抽奖': '룰렛 추첨',
      '立即校时': '시간 동기화', '开始': '시작', '暂停': '일시정지', '重置': '초기화', '分段': '랩', '复制': '복사',
      '开始测速': '측정 시작', '停止': '중지', '刷新': '새로고침', '保存': '저장', '恢复默认': '기본값 복원',
      '暂停监控': '일시정지', '继续监控': '모니터 재개', '复制配置': '요약 복사', 'CPU 负载': 'CPU 사용률',
      'RAM 内存': '메모리 (RAM)', '温度监测': '온도', '显卡负载': 'GPU 사용률', '实时吞吐': '실시간 I/O',
      '实时负载趋势（最近 60 次采样）': '실시간 추세 (최근 60개)',
      '查看本地或世界各地的时间。': '로컬 및 세계 시간을 확인합니다.',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'CPU, 메모리, GPU, 디스크, 네트워크 및 프로세스를 모니터링합니다.',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': '명단, 숫자 또는 가중치 룰렛으로 무작위 추첨을 실행합니다.',
      '全屏舞台 · F11': '전체 화면 · F11', '生成二维码': 'QR 생성', '识别图片': '이미지 인식',
      '选择图片': '이미지 선택', '开始处理': '변환 시작', '打开输出目录': '출력 폴더 열기',
    },
    'ja': {
      '系统工具': 'システム', '网络工具': 'ネットワーク', '图片工具': '画像ツール', '时间工具': '時間ツール', '日常工具': 'ユーティリティ',
      '定时关机': 'シャットダウン予約', '性能负载': 'パフォーマンス', '快捷键查询': 'ショートカット', 'Hosts 管理': 'Hosts 管理',
      '网络测速': '速度テスト', '网络信息': 'ネットワーク情報', '网络诊断': 'ネットワーク診断', '图片工具箱': '画像ツールボックス',
      '二维码工具': 'QR コード', '随机抽奖': 'ランダム抽選',
      '玻璃磨砂': 'フロストガラス', '暗夜磨砂': 'ダークガラス', '极简白': 'ミニマルホワイト', '暖米白': 'ウォームアイボリー', '青瓷绿': 'セラドングリーン', '雾霭蓝': 'ミストブルー', '静谧黑': 'ディープブラック',
      '最近访问': '最近使用', '清空': 'クリア', '界面配色': 'テーマ', '语言': '言語', '☰ 工具': '☰ ツール',
      '搜索工具…': 'ツールを検索…', '打开工具后会显示在这里': '使用したツールがここに表示されます',
      '没有匹配的工具，换个关键词或按 Esc 清空': '一致するツールが見つかりません',
      '动态时钟': 'アナログ時計', '世界时钟': '世界時計', '秒表': 'ストップウォッチ', '倒计时': 'タイマー', '番茄钟': 'ポモドーロ',
      '名单抽奖': 'リスト抽選', '数字抽奖': '数字抽選', '轮盘抽奖': 'ルーレット抽選',
      '立即校时': '時刻を同期', '开始': '開始', '暂停': '一時停止', '重置': 'リセット', '分段': 'ラップ', '复制': 'コピー',
      '开始测速': 'テスト開始', '停止': '停止', '刷新': '更新', '保存': '保存', '恢复默认': '初期設定に戻す',
      '暂停监控': '一時停止', '继续监控': '監視を再開', '复制配置': '情報をコピー', 'CPU 负载': 'CPU 使用率',
      'RAM 内存': 'メモリ (RAM)', '温度监测': '温度', '显卡负载': 'GPU 使用率', '实时吞吐': 'リアルタイム I/O',
      '实时负载趋势（最近 60 次采样）': 'リアルタイム推移（直近 60 サンプル）',
      '查看本地或世界各地的时间。': '現在地および世界各地の時刻を表示します。',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'CPU・メモリ・GPU・ディスク・ネットワーク・プロセスを監視します。',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': 'リスト・数字・重み付きルーレットで抽選できます。',
      '全屏舞台 · F11': '全画面 · F11', '生成二维码': 'QR を生成', '识别图片': '画像を読み取る',
      '选择图片': '画像を選択', '开始处理': '処理を開始', '打开输出目录': '出力フォルダを開く',
    },
    'en': {
      '系统工具': 'System', '网络工具': 'Network', '图片工具': 'Image', '时间工具': 'Time', '日常工具': 'Daily',
      '定时关机': 'Shutdown Timer', '性能负载': 'Performance', '快捷键查询': 'Shortcuts', 'Hosts 管理': 'Hosts Manager',
      '网络测速': 'Speed Test', '网络信息': 'Network Info', '网络诊断': 'Diagnostics', '图片工具箱': 'Image Toolbox',
      '二维码工具': 'QR Tools', '随机抽奖': 'Random Draw',
      '玻璃磨砂': 'Frosted Glass', '暗夜磨砂': 'Dark Glass', '极简白': 'Minimal White', '暖米白': 'Warm Ivory', '青瓷绿': 'Celadon', '雾霭蓝': 'Mist Blue', '静谧黑': 'Deep Black',
      '最近访问': 'Recent', '清空': 'Clear', '界面配色': 'Theme', '语言': 'Language', '☰ 工具': '☰ Tools',
      '搜索工具…': 'Search tools…', '打开工具后会显示在这里': 'Recently opened tools appear here',
      '没有匹配的工具，换个关键词或按 Esc 清空': 'No matching tools. Try another keyword or press Esc.',
      '动态时钟': 'Clock', '世界时钟': 'World Clock', '秒表': 'Stopwatch', '倒计时': 'Countdown', '番茄钟': 'Pomodoro',
      '名单抽奖': 'Name List', '数字抽奖': 'Number Range', '轮盘抽奖': 'Wheel',
      '立即校时': 'Sync Now', '开始': 'Start', '暂停': 'Pause', '重置': 'Reset', '分段': 'Lap', '复制': 'Copy',
      '开始测速': 'Start Test', '停止': 'Stop', '刷新': 'Refresh', '保存': 'Save', '恢复默认': 'Restore Default',
      '暂停监控': 'Pause', '继续监控': 'Resume', '复制配置': 'Copy Summary', 'CPU 负载': 'CPU Load',
      'RAM 内存': 'Memory (RAM)', '温度监测': 'Temperature', '显卡负载': 'GPU Load', '实时吞吐': 'Real-time I/O',
      '实时负载趋势（最近 60 次采样）': 'Live Trend (last 60 samples)',
      '查看本地或世界各地的时间。': 'View local and world time with millisecond precision.',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'Monitor CPU, RAM, GPU, disk, network and top processes in real time.',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': 'Draw randomly by name list, number range, or weighted wheel.',
      '全屏舞台 · F11': 'Fullscreen · F11', '生成二维码': 'Generate QR', '识别图片': 'Decode Image',
      '选择图片': 'Select Images', '开始处理': 'Start', '打开输出目录': 'Open Folder',
    },
    'fr': {
      '系统工具': 'Système', '网络工具': 'Réseau', '图片工具': 'Image', '时间工具': 'Temps', '日常工具': 'Quotidien',
      '定时关机': 'Arrêt programmé', '性能负载': 'Performances', '快捷键查询': 'Raccourcis', 'Hosts 管理': 'Fichier Hosts',
      '网络测速': 'Test de débit', '网络信息': 'Infos réseau', '网络诊断': 'Diagnostics', '图片工具箱': 'Boîte à images',
      '二维码工具': 'Outils QR', '随机抽奖': 'Tirage au sort',
      '玻璃磨砂': 'Verre dépoli', '暗夜磨砂': 'Verre nuit', '极简白': 'Blanc minimal', '暖米白': 'Ivoire chaud', '青瓷绿': 'Céladon', '雾霭蓝': 'Bleu brume', '静谧黑': 'Noir profond',
      '最近访问': 'Récents', '清空': 'Effacer', '界面配色': 'Thème', '语言': 'Langue', '☰ 工具': '☰ Outils',
      '搜索工具…': 'Rechercher…', '打开工具后会显示在这里': 'Les outils récents apparaîtront ici',
      '没有匹配的工具，换个关键词或按 Esc 清空': 'Aucun outil correspondant.',
      '动态时钟': 'Horloge', '世界时钟': 'Horloge mondiale', '秒表': 'Chronomètre', '倒计时': 'Minuteur', '番茄钟': 'Pomodoro',
      '名单抽奖': 'Liste', '数字抽奖': 'Nombres', '轮盘抽奖': 'Roue',
      '立即校时': 'Synchroniser', '开始': 'Démarrer', '暂停': 'Pause', '重置': 'Réinitialiser', '分段': 'Tour', '复制': 'Copier',
      '开始测速': 'Lancer le test', '停止': 'Arrêter', '刷新': 'Actualiser', '保存': 'Enregistrer', '恢复默认': 'Défaut',
      '暂停监控': 'Pause', '继续监控': 'Reprendre', '复制配置': 'Copier le résumé', 'CPU 负载': 'Charge CPU',
      'RAM 内存': 'Mémoire (RAM)', '温度监测': 'Température', '显卡负载': 'Charge GPU', '实时吞吐': 'Débit temps réel',
      '实时负载趋势（最近 60 次采样）': 'Tendance (60 derniers relevés)',
      '查看本地或世界各地的时间。': 'Consultez l’heure locale et mondiale.',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'Surveillez CPU, RAM, GPU, disque, réseau et processus.',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': 'Tirez au sort par liste, nombres ou roue pondérée.',
      '全屏舞台 · F11': 'Plein écran · F11', '生成二维码': 'Générer QR', '识别图片': 'Lire une image',
      '选择图片': 'Choisir images', '开始处理': 'Démarrer', '打开输出目录': 'Ouvrir le dossier',
    },
    'es': {
      '系统工具': 'Sistema', '网络工具': 'Red', '图片工具': 'Imagen', '时间工具': 'Tiempo', '日常工具': 'Diario',
      '定时关机': 'Apagado programado', '性能负载': 'Rendimiento', '快捷键查询': 'Atajos', 'Hosts 管理': 'Gestor Hosts',
      '网络测速': 'Test velocidad', '网络信息': 'Info de red', '网络诊断': 'Diagnóstico', '图片工具箱': 'Editor de imagen',
      '二维码工具': 'Códigos QR', '随机抽奖': 'Sorteo',
      '玻璃磨砂': 'Cristal esmerilado', '暗夜磨砂': 'Cristal oscuro', '极简白': 'Blanco mínimo', '暖米白': 'Marfil cálido', '青瓷绿': 'Celadón', '雾霭蓝': 'Azul bruma', '静谧黑': 'Negro profundo',
      '最近访问': 'Recientes', '清空': 'Limpiar', '界面配色': 'Tema', '语言': 'Idioma', '☰ 工具': '☰ Herramientas',
      '搜索工具…': 'Buscar…', '打开工具后会显示在这里': 'Las herramientas recientes aparecerán aquí',
      '没有匹配的工具，换个关键词或按 Esc 清空': 'No se encontraron herramientas.',
      '动态时钟': 'Reloj', '世界时钟': 'Reloj mundial', '秒表': 'Cronómetro', '倒计时': 'Temporizador', '番茄钟': 'Pomodoro',
      '名单抽奖': 'Lista', '数字抽奖': 'Números', '轮盘抽奖': 'Ruleta',
      '立即校时': 'Sincronizar', '开始': 'Iniciar', '暂停': 'Pausar', '重置': 'Reiniciar', '分段': 'Vuelta', '复制': 'Copiar',
      '开始测速': 'Iniciar prueba', '停止': 'Detener', '刷新': 'Actualizar', '保存': 'Guardar', '恢复默认': 'Restaurar',
      '暂停监控': 'Pausar', '继续监控': 'Reanudar', '复制配置': 'Copiar resumen', 'CPU 负载': 'Carga CPU',
      'RAM 内存': 'Memoria (RAM)', '温度监测': 'Temperatura', '显卡负载': 'Carga GPU', '实时吞吐': 'E/S en vivo',
      '实时负载趋势（最近 60 次采样）': 'Tendencia (últimas 60 muestras)',
      '查看本地或世界各地的时间。': 'Consulta la hora local y mundial.',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'Supervisa CPU, RAM, GPU, disco, red y procesos.',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': 'Sorteo por lista, rango numérico o ruleta ponderada.',
      '全屏舞台 · F11': 'Pantalla completa · F11', '生成二维码': 'Generar QR', '识别图片': 'Leer imagen',
      '选择图片': 'Elegir imágenes', '开始处理': 'Iniciar', '打开输出目录': 'Abrir carpeta',
    },
    'de': {
      '系统工具': 'System', '网络工具': 'Netzwerk', '图片工具': 'Bild', '时间工具': 'Zeit', '日常工具': 'Alltag',
      '定时关机': 'Ausschalt-Timer', '性能负载': 'Leistung', '快捷键查询': 'Tastenkürzel', 'Hosts 管理': 'Hosts-Manager',
      '网络测速': 'Speedtest', '网络信息': 'Netzwerkinfo', '网络诊断': 'Diagnose', '图片工具箱': 'Bild-Toolbox',
      '二维码工具': 'QR-Tools', '随机抽奖': 'Zufallsauswahl',
      '玻璃磨砂': 'Milchglas', '暗夜磨砂': 'Dunkelglas', '极简白': 'Minimal Weiß', '暖米白': 'Warm Elfenbein', '青瓷绿': 'Seladon', '雾霭蓝': 'Nebelblau', '静谧黑': 'Tiefschwarz',
      '最近访问': 'Zuletzt', '清空': 'Leeren', '界面配色': 'Design', '语言': 'Sprache', '☰ 工具': '☰ Tools',
      '搜索工具…': 'Suchen…', '打开工具后会显示在这里': 'Kürzlich geöffnete Tools erscheinen hier',
      '没有匹配的工具，换个关键词或按 Esc 清空': 'Keine passenden Tools gefunden.',
      '动态时钟': 'Uhr', '世界时钟': 'Weltuhr', '秒表': 'Stoppuhr', '倒计时': 'Countdown', '番茄钟': 'Pomodoro',
      '名单抽奖': 'Namensliste', '数字抽奖': 'Zahlen', '轮盘抽奖': 'Glücksrad',
      '立即校时': 'Synchronisieren', '开始': 'Start', '暂停': 'Pause', '重置': 'Zurücksetzen', '分段': 'Runde', '复制': 'Kopieren',
      '开始测速': 'Test starten', '停止': 'Stopp', '刷新': 'Aktualisieren', '保存': 'Speichern', '恢复默认': 'Standard',
      '暂停监控': 'Pause', '继续监控': 'Fortsetzen', '复制配置': 'Übersicht kopieren', 'CPU 负载': 'CPU-Last',
      'RAM 内存': 'Speicher (RAM)', '温度监测': 'Temperatur', '显卡负载': 'GPU-Last', '实时吞吐': 'Echtzeit-I/O',
      '实时负载趋势（最近 60 次采样）': 'Trend (letzte 60 Messwerte)',
      '查看本地或世界各地的时间。': 'Lokale und weltweite Uhrzeit auf Millisekunden genau.',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'CPU, RAM, GPU, Datenträger, Netzwerk und Prozesse überwachen.',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': 'Zufallsauswahl per Liste, Zahlenspanne oder Glücksrad.',
      '全屏舞台 · F11': 'Vollbild · F11', '生成二维码': 'QR erstellen', '识别图片': 'Bild scannen',
      '选择图片': 'Bilder wählen', '开始处理': 'Starten', '打开输出目录': 'Ordner öffnen',
    },
    'pt': {
      '系统工具': 'Sistema', '网络工具': 'Rede', '图片工具': 'Imagem', '时间工具': 'Tempo', '日常工具': 'Diário',
      '定时关机': 'Desligamento', '性能负载': 'Desempenho', '快捷键查询': 'Atalhos', 'Hosts 管理': 'Hosts',
      '网络测速': 'Teste de rede', '网络信息': 'Info de rede', '网络诊断': 'Diagnóstico', '图片工具箱': 'Editor de imagem',
      '二维码工具': 'QR Codes', '随机抽奖': 'Sorteio',
      '玻璃磨砂': 'Vidro fosco', '暗夜磨砂': 'Vidro escuro', '极简白': 'Branco mínimo', '暖米白': 'Marfim quente', '青瓷绿': 'Celadon', '雾霭蓝': 'Azul névoa', '静谧黑': 'Preto profundo',
      '最近访问': 'Recentes', '清空': 'Limpar', '界面配色': 'Tema', '语言': 'Idioma', '☰ 工具': '☰ Ferramentas',
      '搜索工具…': 'Pesquisar…', '打开工具后会显示在这里': 'Ferramentas recentes aparecerão aqui',
      '没有匹配的工具，换个关键词或按 Esc 清空': 'Nenhuma ferramenta encontrada.',
      '动态时钟': 'Relógio', '世界时钟': 'Relógio mundial', '秒表': 'Cronômetro', '倒计时': 'Temporizador', '番茄钟': 'Pomodoro',
      '名单抽奖': 'Lista', '数字抽奖': 'Números', '轮盘抽奖': 'Roleta',
      '立即校时': 'Sincronizar', '开始': 'Iniciar', '暂停': 'Pausar', '重置': 'Redefinir', '分段': 'Volta', '复制': 'Copiar',
      '开始测速': 'Iniciar teste', '停止': 'Parar', '刷新': 'Atualizar', '保存': 'Salvar', '恢复默认': 'Padrão',
      '暂停监控': 'Pausar', '继续监控': 'Retomar', '复制配置': 'Copiar resumo', 'CPU 负载': 'Uso de CPU',
      'RAM 内存': 'Memória (RAM)', '温度监测': 'Temperatura', '显卡负载': 'Uso de GPU', '实时吞吐': 'E/S em tempo real',
      '实时负载趋势（最近 60 次采样）': 'Tendência (últimas 60 amostras)',
      '查看本地或世界各地的时间。': 'Veja a hora local e mundial.',
      '实时监测 CPU、内存、显卡、磁盘、网络速率与高占用进程。': 'Monitore CPU, RAM, GPU, disco, rede e processos.',
      '支持名单抽奖、数字抽奖或自定义比例轮盘抽奖。': 'Sorteie por lista, números ou roleta ponderada.',
      '全屏舞台 · F11': 'Tela cheia · F11', '生成二维码': 'Gerar QR', '识别图片': 'Ler imagem',
      '选择图片': 'Escolher imagens', '开始处理': 'Iniciar', '打开输出目录': 'Abrir pasta',
    },
  };

  let current = 'zh-CN';
  const validCodes = new Set(LANGUAGES.map((l) => l.code));

  function t(key) {
    if (!key) return key;
    const dict = DICTS[current];
    if (dict && Object.prototype.hasOwnProperty.call(dict, key)) return dict[key];
    return key;
  }

  function applyDomTranslations(root = document) {
    // Translate single-text elements safely while preserving their original zh-CN source string.
    const selectors = 'h1, h2, h3, .page-title, .page-subtitle, .card-title, .metric-label, .seg-btn, .theme-picker-title span, .lang-label, .btn, .drawer-trigger, .nav-section-header';
    root.querySelectorAll(selectors).forEach((el) => {
      if (el.id === 'active-theme-name' || el.classList.contains('brand-title')) return;
      if (el.children.length > 0) return;
      const curText = el.textContent.trim();
      if (!curText) return;
      if (!el.dataset.i18nSrc) {
        if (DICTS['en'][curText] || DICTS['zh-TW'][curText]) {
          el.dataset.i18nSrc = curText;
        }
      }
      if (el.dataset.i18nSrc) {
        el.textContent = t(el.dataset.i18nSrc);
      }
    });
    const searchInput = document.getElementById('tool-search');
    if (searchInput) searchInput.placeholder = t('搜索工具…');
    document.documentElement.lang = current;
  }

  function setLanguage(code) {
    current = validCodes.has(code) ? code : 'zh-CN';
    applyDomTranslations(document);
    return current;
  }

  function countHint(total, query, matched) {
    const templates = {
      'zh-CN': query ? `找到 ${matched} 个工具 · Enter 打开` : `${total} 个工具 · 支持拼音 / 首字母`,
      'zh-TW': query ? `找到 ${matched} 個工具 · Enter 開啟` : `${total} 個工具 · 支援拼音 / 首字母`,
      'ko': query ? `${matched}개 검색됨 · Enter` : `도구 ${total}개`,
      'ja': query ? `${matched} 件ヒット · Enter` : `全 ${total} ツール`,
      'en': query ? `${matched} found · Enter` : `${total} tools`,
      'fr': query ? `${matched} trouvé(s) · Entrée` : `${total} outils`,
      'es': query ? `${matched} encontrado(s) · Enter` : `${total} herramientas`,
      'de': query ? `${matched} gefunden · Enter` : `${total} Tools`,
      'pt': query ? `${matched} encontrado(s) · Enter` : `${total} ferramentas`,
    };
    return templates[current] || templates['zh-CN'];
  }

  window.i18n = {
    LANGUAGES,
    get current() { return current; },
    t,
    setLanguage,
    applyDomTranslations,
    countHint,
  };
})();
