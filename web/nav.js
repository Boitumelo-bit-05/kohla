(function () {
  var tabs = [
    {href: "/", label: "Places", icon: '<path d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>'},
    {href: "/deliveries", label: "Deliveries", icon: '<path d="M3 7.5 12 3l9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5 12 12l9-4.5M12 12v9"/>'},
    {href: "/courier", label: "Courier", icon: '<path d="M3 11 21 3l-8 18-2-8z"/>'},
    {href: "/dashboard", label: "Dashboard", icon: '<path d="M5 20V10M12 20V4M19 20v-7"/>'}
  ];
  var html = tabs.map(function (t) {
    var on = t.href === location.pathname ? ' class="on" aria-current="page"' : "";
    return '<a href="' + t.href + '"' + on + '><svg viewBox="0 0 24 24" aria-hidden="true">' +
      t.icon + '</svg><span>' + t.label + '</span></a>';
  }).join("");
  var nav = document.createElement("nav");
  nav.className = "tabbar";
  nav.setAttribute("aria-label", "Main");
  nav.innerHTML = "<div>" + html + "</div>";
  document.body.appendChild(nav);
})();