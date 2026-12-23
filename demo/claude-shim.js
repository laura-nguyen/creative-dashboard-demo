/* Demo shim: stands in for the Claude artifact runtime (window.claude) so the dashboard
   runs as a plain static site. It serves data/sample-db.json as the shared "database",
   disables the live connectors (AppsFlyer, Meta, Google Sheets) and fakes the AI hypothesis
   call with a canned template. No network requests leave the page except the sample file. */
(function () {
  var store = null, ready = fetch("data/sample-db.json").then(function (r) { return r.json(); }).then(function (j) { store = j; }, function () { store = {}; });
  function doc(path) {
    return {
      get: function () { return ready.then(function () { var d = store[path]; return { exists: d !== undefined, data: function () { return d; } }; }); },
      set: function (v) { return ready.then(function () { store[path] = JSON.parse(JSON.stringify(v)); }); }   // kept in memory only
    };
  }
  var caps = {
    db: function () { return { doc: doc }; },
    user: function () { return { me: function () { return Promise.resolve({ name: "Demo user" }); } }; },
    permissions: function () { return { state: function () { return Promise.resolve("unavailable"); }, manage: function () { return Promise.resolve(); } }; },
    // canned stand-in for the AI call: parses the item list out of the prompt and returns generic Test / Success lines
    sample: function () {
      return function (prompt) {
        var m = String(prompt).match(/ITEMS:\n([\s\S]*)$/), items = [];
        try { items = JSON.parse(m[1]); } catch (e) {}
        var out = items.map(function (it) {
          var a = it.tags[0].label, b = it.tags[1].label;
          return { id: it.id, hypothesis: "Test: Produce one new creative that pairs " + a + " with " + b + ", changing nothing else against a recent winner.\nSuccess: IPM above the average of the tagged set after the first 5,000 impressions." };
        });
        return Promise.resolve({ text: JSON.stringify({ items: out }) });
      };
    }
  };
  window.claude = { use: function (name) { return Promise.resolve(caps[name] ? caps[name]() : null); } };   // mcp, downloads, ... resolve null
  document.addEventListener("DOMContentLoaded", function () {
    var bar = document.createElement("div");
    bar.id = "demobar";
    bar.innerHTML = "<b>Demo mode</b> All data is synthetic. Connectors are switched off, so the Refresh buttons do nothing.";
    document.body.insertBefore(bar, document.body.firstChild);
    ["refresh", "irefresh", "wpull", "wsheet"].forEach(function (id) { var b = document.getElementById(id); if (b) { b.disabled = true; b.title = "Disabled in the demo: no live connectors"; } });
  });
})();
