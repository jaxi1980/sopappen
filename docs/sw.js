self.addEventListener("push", (e) => {
  let d = {title: "Sopor i morgon", body: "Dags att ställa ut kärlen."};
  try { d = e.data.json(); } catch (_) {}
  e.waitUntil(self.registration.showNotification(d.title, {body: d.body, icon: "icon-192.png"}));
});
self.addEventListener("notificationclick", (e) => {
  e.notification.close();
  e.waitUntil(clients.openWindow("./"));
});
