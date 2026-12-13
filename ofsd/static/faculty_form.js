// BR-03: only departments of the chosen university; BR-04: only courses of the chosen department
(function () {
  var uni = document.getElementById('university_id');
  var dept = document.getElementById('department_id');
  var items = document.querySelectorAll('.course-item');
  var none = document.getElementById('noCourses');
  var original = dept.dataset.original;

  function filterDepartments() {
    Array.prototype.forEach.call(dept.options, function (o) {
      if (!o.value) return;
      var ok = o.dataset.uni === uni.value;
      o.hidden = !ok; o.disabled = !ok;
      if (!ok && o.selected) dept.value = '';
    });
  }
  function filterCourses() {
    var shown = 0;
    items.forEach(function (el) {
      var ok = el.dataset.dept === dept.value;
      el.classList.toggle('d-none', !ok);
      var cb = el.querySelector('input');
      if (!ok) cb.checked = false;
      if (ok) shown++;
    });
    none.classList.toggle('d-none', shown > 0 || !dept.value);
  }
  uni.addEventListener('change', function () { filterDepartments(); filterCourses(); });
  dept.addEventListener('change', function () {
    // department changed -> old course links are cleared (BR-04)
    if (original && dept.value !== original) {
      items.forEach(function (el) { el.querySelector('input').checked = false; });
    }
    filterCourses();
  });
  filterDepartments(); filterCourses();
})();
