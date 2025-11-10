(function () {
  // ===== Debounce (ES5)
  function debounce(fn, wait) {
    var t;
    return function () {
      var args = arguments;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(null, args); }, wait || 150);
    };
  }

  // Registro global para evitar dobles Swipers
  if (!window.__swipers) window.__swipers = {};

  document.addEventListener("DOMContentLoaded", function () {
    // ===== AOS (opcional)
    if (typeof AOS !== "undefined" && AOS && typeof AOS.init === "function") {
      AOS.init();
    }

    // ===== Menú hamburguesa
    var toggle   = document.getElementById("menu-toggle");
    var navLinks = document.getElementById("nav-links");
    if (toggle && navLinks) {
      toggle.addEventListener("click", function () {
        navLinks.classList.toggle("show");
      });
      var navAs = navLinks.querySelectorAll("a");
      for (var i = 0; i < navAs.length; i++) {
        navAs[i].addEventListener("click", function () {
          navLinks.classList.remove("show");
        });
      }
    }

    // ===== Formulario reservas
    var form = document.querySelector("form");
    if (form) {
      form.addEventListener("submit", function () {
        alert("¡Reserva enviada! Nos pondremos en contacto contigo.");
      });
    }

    // ===== Swiper helpers
    function destroySwiper(selector) {
      var el = document.querySelector(selector);
      if (el && el.swiper) {
        try { el.swiper.destroy(true, true); } catch (e) {}
      }
    }

    function createSwiper(selector, opts) {
      if (!window.Swiper) return null;
      var el = document.querySelector(selector);
      if (!el) return null;
      if (el.swiper) { try { el.swiper.destroy(true, true); } catch (e) {} }
      var instance = new Swiper(selector, opts);
      setTimeout(function () { instance.update(); }, 250);
      return instance;
    }

    // ===== Eventos
    function initSwiperEventos() {
      var sel = '.mySwiper-eventos';
      var el  = document.querySelector(sel);
      if (!el || !window.Swiper) return;

      var slides = el.querySelectorAll('.swiper-wrapper > .swiper-slide');
      var n = slides.length;
      if (!n) return;

      if (el.swiper) { try { el.swiper.destroy(true, true); } catch (e) {} }

      window.__swipers.eventos = new Swiper(sel, {
        slidesPerView: 'auto',
        spaceBetween: 20,
        loop: n > 1,
        centeredSlides: false,
        slidesOffsetBefore: 0,
        slidesOffsetAfter: 0,
        watchOverflow: true,
        observer: true,
        observeParents: true,
        updateOnWindowResize: true,
        autoplay: { delay: 4000, disableOnInteraction: false },
        navigation: { nextEl: '.swiper-button-next-eventos', prevEl: '.swiper-button-prev-eventos' },
        pagination: { el: '.swiper-pagination-eventos', clickable: true },
        on: {
          init: function () { var s = this; setTimeout(function(){ s.update(); }, 150); },
          imagesReady: function () { this.update(); }
        }
      });

      setTimeout(function(){ window.__swipers.eventos.update(); }, 300);
    }

    // ===== Películas
    function initSwiperPeliculas() {
      var sel   = '.mySwiper-peliculas';
      var count = document.querySelectorAll(sel + ' .swiper-slide').length;
      var loop  = count > 2;

      destroySwiper(sel);
      window.__swipers.peliculas = createSwiper(sel, {
        loop: loop,
        autoplay: { delay: 4000, disableOnInteraction: false },
        navigation: { nextEl: ".swiper-button-next-peliculas", prevEl: ".swiper-button-prev-peliculas" },
        pagination: { el: ".swiper-pagination-peliculas", clickable: true },
        breakpoints: {
          0:    { slidesPerView: 1, spaceBetween: 10 },
          768:  { slidesPerView: Math.min(2, count), spaceBetween: 15 },
          1024: { slidesPerView: Math.min(3, count), spaceBetween: 20 }
        }
      });
    }

    // ===== Menú
    function initSwiperMenu() {
      var sel   = '.mySwiper-menu';
      var count = document.querySelectorAll(sel + ' .swiper-slide').length;
      var loop  = count > 2;

      destroySwiper(sel);
      window.__swipers.menu = createSwiper(sel, {
        loop: loop,
        autoplay: { delay: 8000, disableOnInteraction: false },
        navigation: { nextEl: ".swiper-button-next-menu", prevEl: ".swiper-button-prev-menu" },
        pagination: { el: ".swiper-pagination-menu", clickable: true },
        breakpoints: {
          0:    { slidesPerView: 1, spaceBetween: 20 },
          768:  { slidesPerView: Math.min(2, count), spaceBetween: 15 },
          1024: { slidesPerView: Math.min(3, count), spaceBetween: 20 }
        }
      });
    }

    // ===== Inicializar cuando todo cargue
    window.addEventListener('load', function () {
      initSwiperEventos();
      initSwiperPeliculas();
      initSwiperMenu();

      if ('IntersectionObserver' in window) {
        var visObserver = new IntersectionObserver(function (entries) {
          for (var i = 0; i < entries.length; i++) {
            var e = entries[i];
            if (e.isIntersecting && e.target.swiper) {
              try { e.target.swiper.update(); } catch (err) {}
            }
          }
        }, { threshold: 0.1 });

        var obsEls = document.querySelectorAll('.mySwiper-eventos, .mySwiper-peliculas, .mySwiper-menu');
        for (var j = 0; j < obsEls.length; j++) visObserver.observe(obsEls[j]);
      }
    });

    // ===== Re-update al cambiar tamaño
    window.addEventListener('resize', debounce(function () {
      var values = window.__swipers ? Object.values(window.__swipers) : [];
      for (var i = 0; i < values.length; i++) {
        var sw = values[i];
        if (sw && typeof sw.update === 'function') { try { sw.update(); } catch (e) {} }
      }
    }, 200));

    // ===== Modal de video
    var modal   = document.getElementById("video-modal");
    var frame   = document.getElementById("video-frame");
    var closeBtn= document.querySelector(".video-modal-close");

    function toEmbed(url) {
      try {
        var u = new URL(url);
        if (/youtu\.be$/.test(u.hostname)) {
          return "https://www.youtube.com/embed/" + u.pathname.slice(1);
        }
        if (/youtube\.com$/.test(u.hostname)) {
          var id = u.searchParams.get('v');
          if (id) return "https://www.youtube.com/embed/" + id;
          if (u.pathname.indexOf('/embed/') === 0) return url;
        }
        return url;
      } catch (e) { return url; }
    }

    function openModal(link) {
      if (!modal || !frame) return;
      modal.style.display = "flex";
      frame.src = toEmbed(link);
      frame.setAttribute('title', 'Video');
      frame.setAttribute('allowfullscreen', 'true');
      try { frame.focus(); } catch (e) {}
      document.body.style.overflow = 'hidden';
    }

    function closeModal() {
      if (!modal || !frame) return;
      modal.style.display = "none";
      frame.src = "";
      document.body.style.overflow = '';
    }

    var slidesClick = document.querySelectorAll(".evento-slide[data-link]");
    for (var s = 0; s < slidesClick.length; s++) {
      var slide = slidesClick[s];
      slide.style.cursor = "pointer";
      slide.setAttribute('tabindex', '0');
      slide.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        var link = this.getAttribute("data-link");
        if (link) openModal(link);
      });
      slide.addEventListener("keydown", function (e) {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          var link = this.getAttribute("data-link");
          if (link) openModal(link);
        }
      });
    }

    if (closeBtn) closeBtn.addEventListener("click", closeModal);
    window.addEventListener("click", function (e) { if (e.target === modal) closeModal(); });
    window.addEventListener("keydown", function (e) { if (e.key === 'Escape') closeModal(); });

    // ===== Horarios reservas
    var fechaInput = document.getElementById('fecha');
    var horaSelect = document.getElementById('hora');

    function generarHoras(inicio, fin) {
      if (!horaSelect) return;
      horaSelect.innerHTML = '<option value="">Selecciona una hora</option>';
      for (var h = inicio; h <= fin; h++) {
        var mins = ['00', '30'];
        for (var m = 0; m < mins.length; m++) {
          var min = mins[m];
          var horaTexto = ('' + h).padStart(2, '0') + ':' + min;
          var option = document.createElement('option');
          option.value = horaTexto;
          option.textContent = horaTexto;
          horaSelect.appendChild(option);
        }
      }
    }

    function borrarMensajeAnterior() {
      var mensajeExistente = document.getElementById('mensaje-horario');
      if (mensajeExistente && mensajeExistente.parentNode) {
        mensajeExistente.parentNode.removeChild(mensajeExistente);
      }
    }

    function mostrarMensaje(texto) {
      borrarMensajeAnterior();
      var msg = document.createElement('div');
      msg.id = 'mensaje-horario';
      msg.textContent = texto;
      msg.style.color = "#ffe600";
      msg.style.marginTop = "0.5rem";
      msg.style.textAlign = "center";
      msg.style.fontWeight = "bold";
      msg.style.fontFamily = "Arial, sans-serif";
      if (horaSelect && horaSelect.parentNode) {
        if (typeof horaSelect.insertAdjacentElement === 'function') {
          horaSelect.insertAdjacentElement('afterend', msg);
        } else {
          horaSelect.parentNode.appendChild(msg);
        }
      }
    }

    function actualizarHoras() {
      borrarMensajeAnterior();
      if (!fechaInput || !horaSelect) return;

      var ahora = new Date();
      var hoyStr = new Date().toLocaleDateString('sv-SE'); // yyyy-mm-dd
      var seleccionadaStr = fechaInput.value;

      if (!seleccionadaStr) {
        horaSelect.innerHTML = '<option value="">Selecciona una fecha primero</option>';
        return;
      }

      if (seleccionadaStr === hoyStr) {
        var horaActual = ahora.getHours();

        if (horaActual >= 18) {
          horaSelect.innerHTML = '<option value="">No disponible</option>';
          mostrarMensaje(" En este momento no podemos tomar tu reserva para hoy debido a la hora.\n Pero puedes acercarte directamente al lugar; seguro tendremos espacio para ti ✨");
          return;
        }

        var horaMinima = horaActual + 3;
        var horaLimite = 20;

        if (horaMinima > horaLimite) {
          horaSelect.innerHTML = '<option value="">No disponible</option>';
          mostrarMensaje("Ya no hay horarios disponibles con 3 horas de anticipación.");
          return;
        }

        generarHoras(horaMinima, horaLimite);
      } else {
        generarHoras(16, 21); // 4:00 PM a 9:00 PM
      }
    }

    if (fechaInput && horaSelect) {
      fechaInput.addEventListener('change', actualizarHoras);
      var hoyLocal = new Date().toLocaleDateString('sv-SE');
      fechaInput.setAttribute('min', hoyLocal);
      if (fechaInput.value) actualizarHoras();
    }
  });
})();
