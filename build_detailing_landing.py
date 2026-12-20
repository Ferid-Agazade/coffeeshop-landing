import os

os.makedirs('sites_workspace/detailing-baku', exist_ok=True)
html_content = '''<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Детейлинг в Баку | Atelier Detail</title>
  <meta name="description" content="Детейлинг автомобилей в Баку. Полировка кузова, химчистка салона, керамическое покрытие и защитная плёнка. Услуги, цены и запись в WhatsApp.">
  <meta property="og:title" content="Детейлинг в Баку | Atelier Detail">
  <meta property="og:description" content="Детейлинг автомобилей в Баку. Полировка кузова, химчистка салона, керамическое покрытие и защитная плёнка.">
  <meta property="og:image" content="https://ferid-agazade.github.io/ember-bloom-baku/detailing-baku/assets/hero-detailing.webp">
  <link rel="canonical" href="https://ferid-agazade.github.io/ember-bloom-baku/detailing-baku/">
  <meta name="theme-color" content="#F8F6F1">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Manrope:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #F8F6F1;
      --text: #202D29;
      --accent: #245548;
      --muted: #62706A;
      --line: rgba(32, 45, 41, 0.16);
      --white: #FFFFFF;
      --radius: 20px;
      --container: 1280px;
    }

    *, *::before, *::after {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    html {
      scroll-behavior: smooth;
      background-color: var(--bg);
      color: var(--text);
      font-family: 'Manrope', sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    body {
      background-color: var(--bg);
      color: var(--text);
      line-height: 1.6;
      overflow-x: hidden;
    }

    a { color: inherit; text-decoration: none; }
    ul { list-style: none; }

    .container {
      max-width: var(--container);
      margin: 0 auto;
      padding: 0 48px;
    }

    @media (max-width: 768px) {
      .container { padding: 0 20px; }
    }

    /* Header */
    header {
      position: sticky;
      top: 0;
      background-color: var(--bg);
      z-index: 100;
      border-bottom: 1px solid var(--line);
    }

    .header-inner {
      display: flex;
      align-items: center;
      justify-content: space-between;
      height: 92px;
    }

    .logo {
      font-family: 'Cormorant Garamond', serif;
      font-size: 32px;
      font-weight: 600;
      letter-spacing: -0.01em;
      color: var(--text);
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 40px;
    }

    .nav-links a {
      font-size: 15px;
      font-weight: 500;
      color: var(--muted);
      transition: color 0.2s ease;
    }

    .nav-links a:hover { color: var(--text); }

    .nav-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 12px 24px;
      background-color: var(--accent);
      color: var(--white);
      border-radius: 12px;
      font-size: 15px;
      font-weight: 500;
      transition: opacity 0.2s ease;
      border: none;
      cursor: pointer;
    }

    .nav-btn:hover { opacity: 0.9; }

    .mobile-menu-btn {
      display: none;
      background: none;
      border: none;
      cursor: pointer;
      font-size: 24px;
      color: var(--text);
    }

    @media (max-width: 768px) {
      .header-inner { height: 72px; }
      .nav-links { display: none; }
      .mobile-menu-btn { display: block; }
    }

    /* Mobile Menu Modal */
    .mobile-menu {
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background-color: var(--bg);
      z-index: 200;
      display: flex;
      flex-direction: column;
      padding: 24px;
      transform: translateX(100%);
      transition: transform 0.3s ease;
    }

    .mobile-menu.open { transform: translateX(0); }

    .mobile-menu-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 48px;
    }

    .mobile-menu-links {
      display: flex;
      flex-direction: column;
      gap: 24px;
    }

    .mobile-menu-links a {
      font-family: 'Cormorant Garamond', serif;
      font-size: 32px;
      color: var(--text);
    }

    /* Hero */
    .hero { padding: 120px 0 140px; }

    .hero-grid {
      display: grid;
      grid-template-columns: 48% 52%;
      gap: 60px;
      align-items: center;
    }

    .hero-content h1 {
      font-family: 'Cormorant Garamond', serif;
      font-size: 82px;
      font-weight: 600;
      line-height: 1.05;
      letter-spacing: -0.02em;
      margin-bottom: 36px;
      color: var(--text);
    }

    .hero-facts {
      display: flex;
      flex-direction: column;
      gap: 12px;
      margin-bottom: 44px;
      padding-left: 0;
    }

    .hero-fact-item {
      font-size: 17px;
      color: var(--muted);
      position: relative;
      padding-left: 20px;
    }

    .hero-fact-item::before {
      content: '';
      position: absolute;
      left: 0;
      top: 10px;
      width: 6px;
      height: 6px;
      background-color: var(--accent);
      border-radius: 50%;
    }

    .btn-primary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      height: 56px;
      padding: 0 32px;
      background-color: var(--accent);
      color: var(--white);
      border-radius: 14px;
      font-size: 16px;
      font-weight: 500;
      transition: opacity 0.2s ease, transform 0.2s ease;
      border: none;
      cursor: pointer;
    }

    .btn-primary:hover { opacity: 0.92; transform: translateY(-1px); }

    .hero-image-wrap {
      width: 100%;
      height: 600px;
      border-radius: var(--radius);
      overflow: hidden;
    }

    .hero-image-wrap img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center;
    }

    @media (max-width: 968px) {
      .hero { padding: 64px 0 80px; }
      .hero-grid { grid-template-columns: 100%; gap: 40px; }
      .hero-content h1 { font-size: 48px; margin-bottom: 24px; }
      .hero-image-wrap { height: 380px; }
    }

    /* Services & Pricing */
    .services { padding: 120px 0; border-top: 1px solid var(--line); }

    .section-header { margin-bottom: 64px; }

    .section-title {
      font-family: 'Cormorant Garamond', serif;
      font-size: 56px;
      font-weight: 600;
      letter-spacing: -0.01em;
      color: var(--text);
    }

    .services-list { display: flex; flex-direction: column; }

    .service-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 36px 0;
      border-bottom: 1px solid var(--line);
      cursor: pointer;
      transition: background-color 0.2s ease;
    }

    .service-row:hover {
      background-color: rgba(36, 85, 72, 0.03);
      padding-left: 12px;
      padding-right: 12px;
      border-radius: 12px;
    }

    .service-name { font-size: 24px; font-weight: 500; color: var(--text); }

    .service-price {
      font-family: 'Cormorant Garamond', serif;
      font-size: 28px;
      font-weight: 600;
      color: var(--accent);
      white-space: nowrap;
    }

    .services-note { margin-top: 32px; font-size: 15px; color: var(--muted); }

    @media (max-width: 768px) {
      .services { padding: 80px 0; }
      .section-title { font-size: 38px; }
      .service-row { padding: 24px 0; flex-direction: column; align-items: flex-start; gap: 8px; }
      .service-name { font-size: 19px; }
      .service-price { font-size: 22px; }
    }

    /* About Studio */
    .about { padding: 120px 0; border-top: 1px solid var(--line); }

    .about-grid {
      display: grid;
      grid-template-columns: 52% 44%;
      gap: 80px;
      align-items: center;
    }

    .about-image-wrap {
      width: 100%;
      height: 560px;
      border-radius: var(--radius);
      overflow: hidden;
    }

    .about-image-wrap img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center;
    }

    .about-text .section-title { margin-bottom: 24px; }

    .about-lead {
      font-size: 18px;
      color: var(--muted);
      margin-bottom: 48px;
      line-height: 1.7;
    }

    .advantages-list { display: flex; flex-direction: column; gap: 32px; }

    .advantage-item { padding-bottom: 32px; border-bottom: 1px solid var(--line); }

    .advantage-item:last-child { border-bottom: none; padding-bottom: 0; }

    .advantage-number {
      font-family: 'Cormorant Garamond', serif;
      font-size: 20px;
      font-weight: 600;
      color: var(--accent);
      margin-bottom: 8px;
    }

    .advantage-title {
      font-size: 20px;
      font-weight: 600;
      color: var(--text);
      margin-bottom: 8px;
    }

    .advantage-desc {
      font-size: 16px;
      color: var(--muted);
      line-height: 1.6;
    }

    @media (max-width: 968px) {
      .about { padding: 80px 0; }
      .about-grid { grid-template-columns: 100%; gap: 48px; }
      .about-image-wrap { height: 380px; }
      .about-lead { font-size: 16px; margin-bottom: 36px; }
    }

    /* Booking Form */
    .booking { padding: 120px 0; border-top: 1px solid var(--line); background-color: rgba(36, 85, 72, 0.02); }

    .booking-grid {
      display: grid;
      grid-template-columns: 45% 55%;
      gap: 80px;
      align-items: flex-start;
    }

    .booking-info .section-title { margin-bottom: 20px; }

    .booking-desc { font-size: 18px; color: var(--muted); line-height: 1.6; }

    .booking-form {
      background: var(--white);
      padding: 48px;
      border-radius: var(--radius);
      box-shadow: 0 10px 40px rgba(32, 45, 41, 0.04);
      display: flex;
      flex-direction: column;
      gap: 24px;
    }

    .form-group { display: flex; flex-direction: column; gap: 8px; }

    .form-label { font-size: 14px; font-weight: 600; color: var(--text); }

    .form-input, .form-select {
      height: 54px;
      padding: 0 20px;
      border: 1px solid var(--line);
      border-radius: 12px;
      background-color: var(--bg);
      font-family: 'Manrope', sans-serif;
      font-size: 16px;
      color: var(--text);
      transition: border-color 0.2s ease, background-color 0.2s ease;
    }

    .form-input:focus, .form-select:focus { outline: none; border-color: var(--accent); background-color: var(--white); }

    .form-error { font-size: 13px; color: #b33939; display: none; }

    .form-group.error .form-input, .form-group.error .form-select { border-color: #b33939; }

    .form-group.error .form-error { display: block; }

    .preview-box {
      margin-top: 16px;
      padding: 20px;
      background-color: rgba(36, 85, 72, 0.06);
      border-radius: 12px;
      border: 1px dashed var(--accent);
      display: none;
    }

    .preview-box.active { display: block; }

    .preview-title { font-size: 13px; font-weight: 600; color: var(--accent); margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.05em; }

    .preview-content { font-size: 15px; color: var(--text); white-space: pre-wrap; margin-bottom: 16px; line-height: 1.5; }

    .preview-actions { display: flex; gap: 12px; align-items: center; }

    .btn-secondary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      height: 44px;
      padding: 0 20px;
      background-color: var(--text);
      color: var(--white);
      border-radius: 10px;
      font-size: 14px;
      font-weight: 500;
      border: none;
      cursor: pointer;
      transition: opacity 0.2s ease;
    }

    .btn-secondary:hover { opacity: 0.9; }

    .copy-status { font-size: 13px; color: var(--accent); font-weight: 600; }

    .demo-notice { margin-top: 12px; font-size: 13px; color: var(--muted); font-style: italic; }

    @media (max-width: 968px) {
      .booking { padding: 80px 0; }
      .booking-grid { grid-template-columns: 100%; gap: 48px; }
      .booking-form { padding: 24px; }
    }

    /* Footer */
    footer { padding: 64px 0; border-top: 1px solid var(--line); background-color: var(--bg); }

    .footer-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 24px;
    }

    .footer-left { display: flex; flex-direction: column; gap: 8px; }

    .footer-logo { font-family: 'Cormorant Garamond', serif; font-size: 24px; font-weight: 600; color: var(--text); }

    .footer-city { font-size: 15px; color: var(--muted); }

    .footer-right { display: flex; flex-direction: column; gap: 8px; align-items: flex-end; }

    .footer-phone { font-size: 15px; color: var(--text); font-weight: 500; }

    .footer-copy { font-size: 14px; color: var(--muted); }

    .footer-disclaimer { font-size: 13px; color: var(--muted); margin-top: 24px; text-align: center; width: 100%; }

    @media (max-width: 768px) {
      .footer-content { flex-direction: column; align-items: flex-start; }
      .footer-right { align-items: flex-start; }
    }
  </style>
</head>
<body>

  <!-- Header -->
  <header>
    <div class="container header-inner">
      <a href="#" class="logo">Atelier Detail</a>
      <nav class="nav-links">
        <a href="#services">Услуги и цены</a>
        <a href="#about">О студии</a>
        <a href="#booking" class="nav-btn">Записаться</a>
      </nav>
      <button class="mobile-menu-btn" aria-label="Открыть меню">☰</button>
    </div>
  </header>

  <!-- Mobile Menu -->
  <div class="mobile-menu" id="mobileMenu">
    <div class="mobile-menu-header">
      <span class="logo">Atelier Detail</span>
      <button class="mobile-menu-btn" id="closeMobileMenu" aria-label="Закрыть меню">✕</button>
    </div>
    <div class="mobile-menu-links">
      <a href="#services" class="mob-link">Услуги и цены</a>
      <a href="#about" class="mob-link">О студии</a>
      <a href="#booking" class="mob-link">Записаться</a>
    </div>
  </div>

  <main>
    <!-- Hero -->
    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-content">
          <h1>Детейлинг и защита кузова в Баку</h1>
          <ul class="hero-facts">
            <li class="hero-fact-item">Работаем с автомобилями любого класса.</li>
            <li class="hero-fact-item">Защищаем кузов и салон от солнца и пыли.</li>
          </ul>
          <a href="#booking" class="btn-primary">Записаться в WhatsApp ↗</a>
        </div>
        <div class="hero-image-wrap">
          <img src="./assets/hero-detailing.webp" alt="Мастер полирует кузов автомобиля в студии Atelier Detail" fetchpriority="high" width="800" height="600">
        </div>
      </div>
    </section>

    <!-- Services & Pricing -->
    <section class="services" id="services">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">Услуги и цены</h2>
        </div>
        <ul class="services-list">
          <li class="service-row" data-service="Комплексная мойка кузова и салона">
            <span class="service-name">Комплексная мойка кузова и салона</span>
            <span class="service-price">от 40 AZN</span>
          </li>
          <li class="service-row" data-service="Глубокая химчистка салона">
            <span class="service-name">Глубокая химчистка салона</span>
            <span class="service-price">от 180 AZN</span>
          </li>
          <li class="service-row" data-service="Восстановительная полировка кузова">
            <span class="service-name">Восстановительная полировка кузова</span>
            <span class="service-price">от 300 AZN</span>
          </li>
          <li class="service-row" data-service="Нанесение керамического покрытия">
            <span class="service-name">Нанесение керамического покрытия</span>
            <span class="service-price">от 450 AZN</span>
          </li>
          <li class="service-row" data-service="Оклейка зон риска антигравийной плёнкой">
            <span class="service-name">Оклейка зон риска антигравийной плёнкой</span>
            <span class="service-price">от 600 AZN</span>
          </li>
          <li class="service-row" data-service="Полировка фар и защита">
            <span class="service-name">Полировка фар и защита</span>
            <span class="service-price">от 80 AZN</span>
          </li>
        </ul>
        <p class="services-note">Точную стоимость мастер назовёт после осмотра кузова.</p>
      </div>
    </section>

    <!-- About Studio -->
    <section class="about" id="about">
      <div class="container about-grid">
        <div class="about-image-wrap">
          <img src="./assets/studio-detailing.webp" alt="Интерьер и инструменты студии Atelier Detail" loading="lazy" width="800" height="560">
        </div>
        <div class="about-text">
          <h2 class="section-title">О студии</h2>
          <p class="about-lead">В Atelier Detail мы ухаживаем за кузовом и салоном автомобиля. Перед началом работ осматриваем машину, подбираем составы и согласовываем с вами стоимость.</p>
          <div class="advantages-list">
            <div class="advantage-item">
              <div class="advantage-number">01</div>
              <div class="advantage-title">Закрытый сухой бокс</div>
              <div class="advantage-desc">Работаем при направленном освещении, чтобы видеть мелкие царапины и следы полировки.</div>
            </div>
            <div class="advantage-item">
              <div class="advantage-number">02</div>
              <div class="advantage-title">Бережный уход</div>
              <div class="advantage-desc">Подбираем проверенные составы с учётом материала салона и состояния лакокрасочного покрытия.</div>
            </div>
            <div class="advantage-item">
              <div class="advantage-number">03</div>
              <div class="advantage-title">Цена и сроки заранее</div>
              <div class="advantage-desc">До начала работ согласовываем стоимость и время, когда можно забрать автомобиль.</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Booking Form -->
    <section class="booking" id="booking">
      <div class="container booking-grid">
        <div class="booking-info">
          <h2 class="section-title">Когда вам удобно пригнать авто?</h2>
          <p class="booking-desc">Выберите услугу и удобное время. Мастер подтвердит запись в WhatsApp.</p>
        </div>
        <form class="booking-form" id="bookingForm" novalidate>
          <div class="form-group" id="groupName">
            <label class="form-label" for="clientName">Ваше имя</label>
            <input type="text" class="form-input" id="clientName" placeholder="Например, Эльвин" autocomplete="name">
            <span class="form-error">Пожалуйста, введите ваше имя</span>
          </div>

          <div class="form-group" id="groupService">
            <label class="form-label" for="clientService">Услуга</label>
            <select class="form-select" id="clientService">
              <option value="" disabled selected>Выберите услугу</option>
              <option value="Комплексная мойка кузова и салона">Комплексная мойка кузова и салона</option>
              <option value="Глубокая химчистка салона">Глубокая химчистка салона</option>
              <option value="Восстановительная полировка кузова">Восстановительная полировка кузова</option>
              <option value="Нанесение керамического покрытия">Нанесение керамического покрытия</option>
              <option value="Оклейка зон риска антигравийной плёнкой">Оклейка зон риска антигравийной плёнкой</option>
              <option value="Полировка фар и защита">Полировка фар и защита</option>
            </select>
            <span class="form-error">Пожалуйста, выберите услугу</span>
          </div>

          <div class="form-group" id="groupTime">
            <label class="form-label" for="clientTime">Удобное время</label>
            <input type="text" class="form-input" id="clientTime" placeholder="Например, в субботу после 14:00">
            <span class="form-error">Пожалуйста, укажите удобное время</span>
          </div>

          <button type="submit" class="btn-primary">Продолжить в WhatsApp ↗</button>

          <div class="preview-box" id="previewBox" aria-live="polite">
            <div class="preview-title">Предпросмотр сообщения</div>
            <div class="preview-content" id="previewContent"></div>
            <div class="preview-actions">
              <button type="button" class="btn-secondary" id="copyBtn">Скопировать сообщение</button>
              <span class="copy-status" id="copyStatus"></span>
            </div>
            <div class="demo-notice">Демонстрационный режим. Номер WhatsApp пока не подключён.</div>
          </div>
        </form>
      </div>
    </section>
  </main>

  <!-- Footer -->
  <footer>
    <div class="container">
      <div class="footer-content">
        <div class="footer-left">
          <div class="footer-logo">Atelier Detail</div>
          <div class="footer-city">Баку</div>
        </div>
        <div class="footer-right">
          <div class="footer-phone">WhatsApp: +994XXXXXXXXX</div>
          <div class="footer-copy">&copy; 2026 Atelier Detail</div>
        </div>
      </div>
      <div class="footer-disclaimer">Демонстрационный сайт. Услуги и цены приведены в качестве примера.</div>
    </div>
  </footer>

  <script>
    const WHATSAPP_PHONE = '+994XXXXXXXXX';

    // Mobile menu toggle
    const mobileMenu = document.getElementById('mobileMenu');
    const mobileMenuBtn = document.querySelector('.mobile-menu-btn');
    const closeMobileMenu = document.getElementById('closeMobileMenu');
    const mobLinks = document.querySelectorAll('.mob-link');

    mobileMenuBtn.addEventListener('click', () => {
      mobileMenu.classList.add('open');
    });

    closeMobileMenu.addEventListener('click', () => {
      mobileMenu.classList.remove('open');
    });

    mobLinks.forEach(link => {
      link.addEventListener('click', () => {
        mobileMenu.classList.remove('open');
      });
    });

    // Service rows click integration
    const serviceRows = document.querySelectorAll('.service-row');
    const clientServiceSelect = document.getElementById('clientService');
    const bookingSection = document.getElementById('booking');
    const clientNameInput = document.getElementById('clientName');

    serviceRows.forEach(row => {
      row.addEventListener('click', () => {
        const serviceName = row.getAttribute('data-service');
        clientServiceSelect.value = serviceName;
        bookingSection.scrollIntoView({ behavior: 'smooth' });

        // Hide preview if data changed
        document.getElementById('previewBox').classList.remove('active');

        // Focus first unfilled or name field
        if (!clientNameInput.value.trim()) {
          clientNameInput.focus();
        } else {
          document.getElementById('clientTime').focus();
        }
      });
    });

    // Form submission & WhatsApp logic
    const bookingForm = document.getElementById('bookingForm');
    const clientTimeInput = document.getElementById('clientTime');
    const previewBox = document.getElementById('previewBox');
    const previewContent = document.getElementById('previewContent');
    const copyBtn = document.getElementById('copyBtn');
    const copyStatus = document.getElementById('copyStatus');

    // Hide preview on any input change
    [clientNameInput, clientServiceSelect, clientTimeInput].forEach(input => {
      input.addEventListener('input', () => {
        previewBox.classList.remove('active');
      });
      input.addEventListener('change', () => {
        previewBox.classList.remove('active');
      });
    });

    bookingForm.addEventListener('submit', (e) => {
      e.preventDefault();
      let isValid = true;

      // Validate Name
      const groupName = document.getElementById('groupName');
      if (!clientNameInput.value.trim()) {
        groupName.classList.add('error');
        isValid = false;
      } else {
        groupName.classList.remove('error');
      }

      // Validate Service
      const groupService = document.getElementById('groupService');
      if (!clientServiceSelect.value) {
        groupService.classList.add('error');
        isValid = false;
      } else {
        groupService.classList.remove('error');
      }

      // Validate Time
      const groupTime = document.getElementById('groupTime');
      if (!clientTimeInput.value.trim()) {
        groupTime.classList.add('error');
        isValid = false;
      } else {
        groupTime.classList.remove('error');
      }

      if (!isValid) {
        // Focus first error field
        const firstError = bookingForm.querySelector('.form-group.error input, .form-group.error select');
        if (firstError) firstError.focus();
        return;
      }

      const name = clientNameInput.value.trim();
      const service = clientServiceSelect.value;
      const time = clientTimeInput.value.trim();

      const message = `Здравствуйте! Хочу записаться в Atelier Detail.\n\nИмя: ${name}\nУслуга: ${service}\nУдобное время: ${time}\n\nПодскажите, пожалуйста, свободно ли это время?`;

      // Check if WhatsApp phone is demo (contains X or invalid)
      const isDemo = WHATSAPP_PHONE.includes('X') || !/^\\+\\d{10,15}$/.test(WHATSAPP_PHONE.replace(/\\D/g, ''));

      if (isDemo) {
        previewContent.textContent = message;
        previewBox.classList.add('active');
        copyStatus.textContent = '';
        previewBox.scrollIntoView({ behavior: 'smooth' });
      } else {
        const cleanPhone = WHATSAPP_PHONE.replace(/\\D/g, '');
        const encodedUrl = `https://wa.me/${cleanPhone}?text=${encodeURIComponent(message)}`;
        window.open(encodedUrl, '_blank');
      }
    });

    // Copy button logic
    copyBtn.addEventListener('click', () => {
      const textToCopy = previewContent.textContent;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(textToCopy).then(() => {
          copyStatus.textContent = 'Сообщение скопировано';
          setTimeout(() => { copyStatus.textContent = ''; }, 3000);
        }).catch(() => {
          fallbackCopy(textToCopy);
        });
      } else {
        fallbackCopy(textToCopy);
      }
    });

    function fallbackCopy(text) {
      const textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.style.position = 'fixed';
      document.body.appendChild(textarea);
      textarea.focus();
      textarea.select();
      try {
        const successful = document.execCommand('copy');
        if (successful) {
          copyStatus.textContent = 'Сообщение скопировано';
        } else {
          copyStatus.textContent = 'Не удалось скопировать. Выделите текст вручную.';
        }
      } catch (err) {
        copyStatus.textContent = 'Не удалось скопировать. Выделите текст вручную.';
      }
      document.body.removeChild(textarea);
      setTimeout(() => { copyStatus.textContent = ''; }, 4000);
    }
  </script>
</body>
</html>'''

with open('sites_workspace/detailing-baku/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print('Successfully wrote index.html, size:', len(html_content))