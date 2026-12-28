// The tour of "Smuggled and Trafficked": one step per control, in the order a reader meets them.
// Engine: tour.js (shared with the other apps). Each step sets its own scene through window.APP,
// so Back and Next work in any order. index.html starts it from the "App tutorial" buttons.
(function(){
'use strict';

window.TOUR_STEPS = [
  {at:'#side h1', say:'Two crimes on one road: smuggling, a paid ride across a border, and trafficking, a trap. This app follows both in Serbia from 1991 to 2026.',
    act:function(){ APP.stop(); APP.setYear(2025); APP.showYear(2025); }},
  {at:'#langBtn', say:'Switch between English and Serbian. The page reloads in the other language.'},
  {at:'#play', say:'Play the narrated story, year by year. Press again to pause; Play carries on from the same line.'},
  {at:'#speed', say:'Playback speed: 1, 2, 4 or half speed. Quiet years run at double speed.', click:true},
  {at:'#nextStop', say:'Step back and forth through the story, one narrated stop at a time.'},
  {at:'#narr', say:'Turn the spoken narration on or off. Off, each line stays under the map long enough to read.'},
  {at:'#caption', say:'The narration line, then what changed in the reports this year: places newly named, places no longer named.'},
  {at:'#chart', say:'The chart is the time control: drag or click it, or use the arrow keys. Each lane is one source; the dashed line is the year on the map.',
    act:function(){ APP.setYear(2015); APP.showYear(2015); }},
  {at:'#chart .evs', say:'Each mark is something done about it: a law, a fence, an agreement, a report. Point at one for a summary; click it for the full text and its sources.'},
  {at:'#ranges', say:'Zoom the chart to the years with the most data.'},
  {at:'#mapBox', say:'The map for the year shown. Pink and orange lines run to where the US report says Serbian victims were taken; green lines come from where foreign victims found in Serbia came from; blue lines are the people Frontex detected on the route, by nationality.',
    act:function(){ APP.setYear(2022); APP.showYear(2022); }},
  {at:'#dirs', say:'Show all flows, or only Serbians (abroad and within Serbia), only foreigners exploited in Serbia, or only people taken or smuggled through it. The chart follows.', click:true,
    act:function(){ APP.dir('srb'); }},
  {at:'#mapKey', say:'The key: tap a color to hide or show that kind of flow. The number is how many lines it has this year.',
    act:function(){ APP.dir('all'); var t = document.getElementById('keyTog'); if(t.getAttribute('aria-expanded') !== 'true'){ t.click(); } }},
  {at:'#mtog', say:'Zoom, pan, the globe and your location, folded away until you need them.',
    act:function(){ APP.dir('all'); }},
  {at:'#fsBtn', say:'Full screen: only the chart and the map, with a bar between them to drag.'},
  {at:'#info', say:'Details for the year, event or country you picked, with the US report in its own words and every source linked.'},
  {at:'#appSearch', say:'Search everything: events, countries, the reports and the narration. A narration result starts the story at those words.'},
  {at:'#mapLayers', say:'Turn layers and their categories on and off, as in a GIS layer list.'}
];
})();
