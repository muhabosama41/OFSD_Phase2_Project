// FR-16: department choices are limited to the selected university
(function () {
  var uni = document.getElementById('university_id');
  var dept = document.getElementById('department_id');
  if (!uni || !dept) return;
  uni.addEventListener('change', function () {
    dept.innerHTML = '<option value="">All departments</option>';
    if (!uni.value) return;
    fetch('/api/departments?university_id=' + encodeURIComponent(uni.value))
      .then(function (r) { return r.json(); })
      .then(function (rows) {
        rows.forEach(function (d) {
          var o = document.createElement('option');
          o.value = d.id; o.textContent = d.name; dept.appendChild(o);
        });
      });
  });
})();
