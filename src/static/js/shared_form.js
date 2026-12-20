// FR-10 participant picker and FR-11 custom split helper. Owner: Haneen Abd El-Karim Mohamed.
// The server checks everything again; this script only makes the form easier to use.
document.addEventListener("DOMContentLoaded", function () {
  var list = document.getElementById("participantList");
  var total = document.getElementById("totalAmount");
  var remaining = document.getElementById("remainingLine");
  var payer = document.getElementById("paid_by");
  var csrf = document.querySelector('meta[name="csrf-token"]').content;

  function mode() {
    var checked = document.querySelector(".split-mode:checked");
    return checked ? checked.value : "equal";
  }

  function updateRemaining() {
    if (mode() !== "custom") return;
    var cents = Math.round((parseFloat(total.value) || 0) * 100);
    list.querySelectorAll("input.share-input").forEach(function (i) {
      cents -= Math.round((parseFloat(i.value) || 0) * 100);
    });
    var text = (Math.abs(cents) / 100).toFixed(2) + " EGP";
    remaining.textContent = cents === 0 ? "Shares add up to the total." :
      (cents > 0 ? "Remaining to assign: " + text : "Shares are " + text + " more than the total.");
    remaining.className = "small custom-only " + (cents === 0 ? "text-success" : "text-danger");
  }

  function toggleMode() {
    document.querySelectorAll(".custom-only").forEach(function (el) {
      el.style.display = mode() === "custom" ? "" : "none";
    });
    updateRemaining();
  }

  function count() { return list.querySelectorAll("li").length; }

  function addRow(userId, name) {
    var li = document.createElement("li");
    li.className = "list-group-item d-flex justify-content-between align-items-center";
    li.dataset.user = userId;
    var label = document.createElement("span");
    label.innerHTML = '<i class="bi bi-person"></i> ';
    label.appendChild(document.createTextNode(name));
    var right = document.createElement("span");
    right.className = "d-flex gap-2";
    right.innerHTML =
      '<input type="hidden" name="participant_ids" value="' + userId + '">' +
      '<input class="form-control form-control-sm share-input custom-only" type="number" step="0.01" min="0.01" name="share_' + userId + '" placeholder="Share">' +
      '<button type="button" class="btn btn-sm btn-outline-danger remove-participant" aria-label="Remove">&times;</button>';
    li.appendChild(label);
    li.appendChild(right);
    list.appendChild(li);
    if (payer) {
      var opt = document.createElement("option");
      opt.value = userId;
      opt.textContent = name;
      payer.appendChild(opt);
    }
    toggleMode();
  }

  var btn = document.getElementById("lookupBtn");
  if (btn) {
    var email = document.getElementById("lookupEmail");
    var msg = document.getElementById("lookupMsg");
    function lookup() {
      if (!email.value.trim()) return;
      if (count() >= 20) { msg.textContent = "A shared expense can have at most 20 participants."; msg.className = "small mb-2 text-danger"; return; }
      fetch(window.FINPACT_LOOKUP_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify({ email: email.value })
      }).then(function (r) { return r.json(); }).then(function (data) {
        if (!data.found) { msg.textContent = data.message; msg.className = "small mb-2 text-danger"; return; }
        if (list.querySelector('li[data-user="' + data.userId + '"]')) {
          msg.textContent = data.name + " is already a participant."; msg.className = "small mb-2 text-danger"; return;
        }
        addRow(data.userId, data.name);
        msg.textContent = data.name + " added."; msg.className = "small mb-2 text-success";
        email.value = "";
      });
    }
    btn.addEventListener("click", lookup);
    email.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); lookup(); } });
  }

  list.addEventListener("click", function (e) {
    if (!e.target.classList.contains("remove-participant")) return;
    var li = e.target.closest("li");
    if (payer) {
      var opt = payer.querySelector('option[value="' + li.dataset.user + '"]');
      if (opt) opt.remove();
    }
    li.remove();
    updateRemaining();
  });
  list.addEventListener("input", updateRemaining);
  if (total) total.addEventListener("input", updateRemaining);
  document.querySelectorAll(".split-mode").forEach(function (r) { r.addEventListener("change", toggleMode); });
  toggleMode();
});
