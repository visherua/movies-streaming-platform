var lampainit_invc = {};

window.lampa_settings.torrents_use = true;
window.lampa_settings.account_use = false;
window.lampa_settings.account_sync = false;
window.lampa_settings.socket_use = false;
window.lampa_settings.socket_methods = false;
window.lampa_settings.plugins_store = false;
window.lampa_settings.feed = false;
window.lampa_settings.services = false;
window.lampa_settings.mirrors = false;

lampainit_invc.appload = function () {
    var originalBuildUrl = Lampa.Utils.buildUrl;
    Lampa.Utils.buildUrl = function (base, path, params) {
        if (/\/ts\/?$/.test(base) && (path === '/torznab/search/' || path === '/search/')) return base.replace(/\/+$/, '') + path + '?' + params.map(function (p) { return encodeURIComponent(p.name) + '=' + encodeURIComponent(p.value); }).join('&');
        return originalBuildUrl.apply(this, arguments);
    };
    Lampa.Storage.set('parser_use', true); Lampa.Storage.set('jackett_url', window.location.host); Lampa.Storage.set('jackett_key', '1');
};

lampainit_invc.appready = function () {};

lampainit_invc.first_initiale = function () {
    Lampa.Storage.set('source', 'tmdb');
    Lampa.Storage.set('proxy_tmdb', true);
    Lampa.Storage.set('parser_use', true); Lampa.Storage.set('jackett_url', window.location.host); Lampa.Storage.set('jackett_key', '1');
    
    
};


