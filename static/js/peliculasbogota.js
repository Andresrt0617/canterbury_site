// static/js/peliculasbogota.js
(function () {
  // Cuenta slides dentro de un Swiper
  const countSlides = (sel) => document.querySelectorAll(`${sel} .swiper-slide`).length;

  // Breakpoints idénticos a Eventos
  function perViewBreakpoints(n) {
    return {
      0:    { slidesPerView: 1,               spaceBetween: 16 },
      768:  { slidesPerView: Math.min(2, n),  spaceBetween: 15 },
      1024: { slidesPerView: Math.min(3, n),  spaceBetween: 20 },
    };
  }

  // Inicializa el Swiper de Películas (idéntico al de Eventos)
  function initPeliculas() {
    const sel = ".mySwiper-peliculas";
    const n   = countSlides(sel);
    if (!document.querySelector(sel)) return;

    // Si ya existe una instancia previa (navegaciones PJAX, Turbolinks, etc.)
    if (document.querySelector(sel).swiper) {
      document.querySelector(sel).swiper.destroy(true, true);
    }

    new Swiper(sel, {
      loop: n > 1,
      watchOverflow: true,
      spaceBetween: 16,
      navigation: {
        nextEl: ".swiper-button-next-peliculas",
        prevEl: ".swiper-button-prev-peliculas"
      },
      pagination: {
        el: ".swiper-pagination-peliculas",
        clickable: true
      },
      breakpoints: perViewBreakpoints(n)
    });
  }

  // Listo cuando el DOM carga
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initPeliculas);
  } else {
    initPeliculas();
  }
})();
