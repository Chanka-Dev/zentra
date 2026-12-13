(function () {
  const datosElement = document.getElementById("grafico-cuentas-data");
  if (!datosElement) {
    throw new Error("No se encontraron los datos del gráfico de cuentas.");
  }

  const datos = JSON.parse(datosElement.textContent);
  const canvas = document.getElementById("grafico-cuentas");
  if (!canvas) {
    return;
  }

  if (!window.Chart) {
    throw new Error("Chart.js no está disponible para inicializar el dashboard.");
  }

  if (
    !Array.isArray(datos.labels) ||
    !Array.isArray(datos.data) ||
    datos.labels.length !== datos.data.length
  ) {
    throw new Error("Los datos del gráfico de cuentas tienen un formato inválido.");
  }

  new window.Chart(canvas, {
    type: "bar",
    data: {
      labels: datos.labels,
      datasets: [
        {
          label: "Cuentas activas",
          data: datos.data,
          backgroundColor: "#2F5BFF",
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: {
          grid: {
            display: false,
          },
          ticks: {
            color: "#5B6678",
          },
        },
        y: {
          beginAtZero: true,
          grid: {
            color: "#EEF1F6",
          },
          ticks: {
            color: "#5B6678",
            precision: 0,
          },
        },
      },
      plugins: {
        tooltip: {
          backgroundColor: "#0B0F14",
          titleColor: "#FFFFFF",
          bodyColor: "#FFFFFF",
        },
      },
    },
  });
})();
