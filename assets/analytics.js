/* 메이커팀 방문·문의 측정 (GA4·구글 애즈·네이버). 카카오 픽셀도 받으면 여기에 추가한다. */
(function () {
  var GA = 'G-YH21S891TE';
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA;
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('js', new Date());
  gtag('config', GA);
  // 구글 애즈 전환: (주)위메이커 계정 전환 액션 '문의 클릭·접수(카톡·전화·메일·양식)' (2026-11-27)
  var AW = 'AW-16592913405';
  var AW_LEAD = AW + '/T557CJ36rsAdEP2Hj-g9';
  gtag('config', AW);
  function adsLead() { gtag('event', 'conversion', { send_to: AW_LEAD }); }

  // 네이버 프리미엄 로그분석·전환 추적 (공통 인증키, 2026-12-01). 전환 유형은 세 사이트 공통:
  // custom001 카톡 채팅, custom002 전화, custom003 메일, custom004 문자, lead 문의 양식 접수
  var NV = 's_5690bace193c';
  window.wcs_add = window.wcs_add || {};
  window.wcs_add['wa'] = NV;
  var ns = document.createElement('script');
  ns.async = true;
  ns.src = 'https://wcs.naver.net/wcslog.js';
  ns.onload = function () {
    try { if (window.wcs) { window.wcs.inflow('makeateam.co.kr'); window.wcs_do(); } } catch (e) {}
  };
  document.head.appendChild(ns);
  function nvConv(t) {
    try { if (window.wcs) { window.wcs_add['wa'] = NV; window.wcs.trans({ type: t }); } } catch (e) {}
  }

  // 카카오톡 상담·메일·전화 클릭을 문의 행동으로 기록
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a') : null;
    if (!a) return;
    var h = a.getAttribute('href') || '';
    if (h.indexOf('pf.kakao.com') > -1 && h.indexOf('/friend') > -1) { gtag('event', 'kakao_channel_add', { page_path: location.pathname }); }
    else if (h.indexOf('pf.kakao.com') > -1) { gtag('event', 'kakao_chat_click', { page_path: location.pathname }); adsLead(); nvConv('custom001'); }
    else if (h.indexOf('tel:') === 0) { gtag('event', 'phone_click', { page_path: location.pathname }); adsLead(); nvConv('custom002'); }
    else if (h.indexOf('mailto:') === 0 && h.indexOf('%ED%98%91%EB%A0%A5%ED%8C%80') > -1) { gtag('event', 'partner_apply_click', { page_path: location.pathname }); }  // 협력팀 지원 메일은 고객 문의 전환에서 뺌
    else if (h.indexOf('mailto:') === 0) { gtag('event', 'email_click', { page_path: location.pathname }); adsLead(); nvConv('custom003'); }
    else if (h.indexOf('sms:') === 0) { gtag('event', 'sms_click', { page_path: location.pathname }); adsLead(); nvConv('custom004'); }
  }, true);

  // 홈페이지 문의 양식 접수 완료
  window.matTrackLead = function () { gtag('event', 'generate_lead', { form: 'contact' }); adsLead(); nvConv('lead'); };
})();
