(function () {
  "use strict";
  var COLORS = {
    AGRICULTURAL: "#2e7d32",
    RESIDENTIAL: "#1565c0",
    COMMERCIAL: "#c62828",
    OTHER: "#757575",
  };

  // Set zoom to 13 so it's wide enough to catch the parcels
  var map = L.map("map").setView([31.243268, 75.685535], 13);

  // Esri Tiles (free, no API key)
  L.tileLayer(
    "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    {
      maxZoom: 19,
      attribution: "Tiles &copy; Esri",
    },
  ).addTo(map);

  L.control.scale({ imperial: false }).addTo(map);

  var geoLayer = null;
  var selected = null;
  var hasZoomed = false; // Prevent the map from jumping around on every move

  function styleFor(f) {
    var t = (f.properties.land_type || "").toUpperCase();
    var c = COLORS[t] || COLORS.OTHER;
    return { color: c, weight: 2, fillColor: c, fillOpacity: 0.35 };
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      }[c];
    });
  }

  function setText(id, v) {
    document.getElementById(id).textContent = v == null || v === "" ? "—" : v;
  }

  function select(feature, layer) {
    if (selected && geoLayer) geoLayer.resetStyle(selected);
    selected = layer;
    layer.setStyle({ weight: 4, fillOpacity: 0.65 });
    var p = feature.properties;
    document.getElementById("sidebar-empty").classList.add("d-none");
    document.getElementById("sidebar-content").classList.remove("d-none");
    setText("sd-parcel-id", p.parcel_id);
    setText("sd-survey", p.survey_number);
    setText("sd-village", p.village);
    setText("sd-tehsil", p.tehsil);
    setText("sd-district", p.district);
    setText("sd-area", p.area_hectares ? p.area_hectares + " ha" : null);
    setText("sd-type", p.land_type);
    setText("sd-holder", p.recorded_holder);
    var badge = document.getElementById("sd-status-badge");
    var st = (p.verification_status || "UNVERIFIED").toUpperCase();
    badge.textContent = st;
    badge.className =
      "badge mb-2 " +
      (st === "VERIFIED"
        ? "bg-success"
        : st === "DEMO"
          ? "bg-warning text-dark"
          : "bg-secondary");
    var link = document.getElementById("sd-details-link");
    if (p.id) {
      link.href = "/parcels/" + p.id + "/";
      link.classList.remove("disabled");
    }
  }

  function onEach(feature, layer) {
    var p = feature.properties;
    layer.bindPopup(
      "<strong>" +
        esc(p.parcel_id) +
        "</strong><br>Survey: " +
        esc(p.survey_number) +
        "<br>Village: " +
        esc(p.village),
    );
    layer.on("click", function () {
      select(feature, layer);
    });
  }

  function currentBbox() {
    var b = map.getBounds();
    return [b.getWest(), b.getSouth(), b.getEast(), b.getNorth()]
      .map(function (n) {
        return n.toFixed(6);
      })
      .join(",");
  }

  function load(url) {
    fetch(url)
      .then(function (r) {
        return r.ok ? r.json() : Promise.reject();
      })
      .then(function (data) {
        console.log("Fetched data:", data); // Debug log

        if (geoLayer) map.removeLayer(geoLayer);
        selected = null;

        // Unwrap DRF pagination if present
        var geojson = data.results ? data.results : data;

        if (!geojson.features || !geojson.features.length) {
          document.getElementById("sidebar-empty").classList.remove("d-none");
          document.getElementById("sidebar-empty").textContent =
            "No parcels in this view.";
          document.getElementById("sidebar-content").classList.add("d-none");
          return;
        }

        geoLayer = L.geoJSON(geojson, {
          style: styleFor,
          onEachFeature: onEach,
        }).addTo(map);

        // Zoom to the parcels ONLY on the first load
        if (!hasZoomed) {
          var bounds = geoLayer.getBounds();
          if (bounds.isValid()) {
            map.fitBounds(bounds);
            hasZoomed = true;
          }
        }
      })
      .catch(function (err) {
        console.error("Fetch error:", err);
      });
  }

  map.whenReady(function () {
    load("/api/gis/parcels/?bbox=" + currentBbox());
  });

  map.on("moveend", function () {
    load("/api/gis/parcels/?bbox=" + currentBbox());
  });

  document
    .getElementById("filter-type")
    .addEventListener("change", function () {
      var t = this.value;
      var url =
        "/api/gis/parcels/?bbox=" +
        currentBbox() +
        (t ? "&land_type=" + t : "");
      load(url);
    });

  document.getElementById("btn-search").addEventListener("click", function () {
    var q = document.getElementById("map-search").value.trim();
    if (!q) return;
    fetch("/api/gis/parcels/search/?q=" + encodeURIComponent(q))
      .then(function (r) {
        return r.ok ? r.json() : Promise.reject();
      })
      .then(function (data) {
        var geojson = data.results ? data.results : data;

        if (!geojson.features || !geojson.features.length) {
          alert("No parcel found: " + q);
          return;
        }
        if (geoLayer) map.removeLayer(geoLayer);
        geoLayer = L.geoJSON(geojson, {
          style: styleFor,
          onEachFeature: onEach,
        }).addTo(map);
        var b = geoLayer.getBounds();
        if (b.isValid()) map.fitBounds(b);
      })
      .catch(function () {});
  });
})();
