/* Coördinaten in meters, zoals in de webkijker. Het statief is [x, hoogte, z,
   draai°, helling°, rol°, lens in mm, verschuiving x, verschuiving y].
   De verschuivingen zijn fracties van de beeldbreedte. Zie Bronnen.md. */
(() => {
  const ran = nr => 'https://hdl.handle.net/21.12122/'+nr;
  const kb = urn => 'https://resolver.kb.nl/resolve?urn='+urn;
  const handelsblad = ['Algemeen Handelsblad · 8 aug. 1894',kb('ddd:010147448:mpeg21:a0009')];
  const hua = 'https://hetutrechtsarchief.nl/beeldmateriaal/detail/5ad4c159-a8bc-5a4e-b09f-a7216f84d5a8';
  const plekken = [
    {
      id:'F33007', zone:'Stationsplein', naam:'Aan de tramrails', jaar:'1930', bron:ran(265947),
      formaat:[1881,1315], statief:[37.84,1.7,83.52,27.81,3.67,0,43.89], aanloop:1,
      lijnen:'de daklijnen', detail:[.379,.58,6], alt:'Tramsporen lopen naar het station. Er staan bussen voor de gevel.',
      vraag:'Wat kon je doen als de kapper het te druk had en je trein bijna vertrok?',
      titel:'Zelf scheren voor vertrek',
      tekst:'Links van de grote kap staat COIFFEUR op het zonnescherm. Op 1 mei 1926 opende P. W. van der Meer hier een herenkapsalon. Wie bij drukte niet wilde wachten, kon een klaargelegd scheermes pakken en zichzelf scheren.',
      extra:'De krant prees de marmeren vloer van de nieuwe zaak. Op die plek zaten eerst de toiletten. Loop in het model naar de uitgang, draai je naar links en zoek de gestreepte kapperspaal naast de deur.',
      meer:['Provinciale Geldersche en Nijmeegsche Courant · 30 april 1926',kb('MMRANM02:000024723:mpeg21:a0004')]
    },
    {
      id:'GN8177', zone:'Stationsplein', naam:'Tegenover de klok', jaar:'ca. 1930', bron:ran(17740), soort:'Glasnegatief',
      formaat:[3972,2688], statief:[-15.55,1.28,54.54,-19.31,8.93,.01,33.4], aanloop:15,
      lijnen:'de torens', detail:[.555,.64,3.6], alt:'De voorgevel met klok, een lichtmast, een hoge witte zuil en twee wandelaars.',
      vraag:'Bij welk feest hoorde die witte zuil met wielen?',
      titel:'Om twintig over elf',
      tekst:'De beeldbank zegt ‘ca. 1930’. Maar kijk naar die witte zuil met wielen, rechts van de klok. Die lijkt bij het feest van 30 maart 1940 te horen. Om 11.20 uur reed toen de officiële elektrische trein uit Arnhem binnen. Op het plein stond het publiek klaar.',
      extra:'De beschrijving van een lichtzuil in de feestweek van 1940 past bij wat je hier ziet. De opnamedag blijft onzeker. In het model van 1935–1939 ontbreekt de tijdelijke versiering.',
      meer:['De aankomst · PGNC, 30 maart 1940',kb('MMRANM02:000034691:mpeg21:a0008')],
      dossier:[['Lichtzuil · Algemeen Handelsblad, 23 maart 1940',kb('KBNRC01:000088163:mpeg21:a0040')]]
    },
    {
      id:'GN11218', snede:70, zone:'Stationsplein', naam:'Op de trappen van de uitgang', jaar:'1935', bron:ran(279001), soort:'Glasnegatief',
      formaat:[5317,4041], statief:[-12.986,1.213,8.832,-9.43,5.9,1.77,44.6,.0311,-.0274], aanloop:0,
      lijnen:'de deurposten', detail:[.517,.56,2.3], alt:'Studenten staan op de trappen voor twee geopende deuren met borden Geen toegang.',
      vraag:'Waarom staan deze studenten op de trap met hun hand aan de pet?',
      titel:'Witte petten op de trap',
      tekst:'De man met de hoed in zijn hand is pater Hoogeweegen, de moderator van studentencorps Carolus Magnus. Waarom staat de groep hier? Het glasnegatief geeft geen uitsluitsel. Bij de afdruk van dezelfde foto staat dat de studenten aankwamen voor een manifestatie.',
      extra:'Kijk boven de hoofden. Boven beide doorgangen staat ‘Geen toegang’. Dit was de uitgang. Op de foto van het plein zie je die deuren links terug, achter de fotograaf met zijn statief. Bij de klok staat het vaandel van Carolus Magnus.',
      vervolg:'Van beide beelden bewaart het archief ook een afdruk. F52464 noemt de manifestatie en F52465 de aankomst van Carolus Magnus. De vier beschrijvingen geven 1935 als jaar. Welke manifestatie het was en of de twee opnamen op dezelfde dag zijn gemaakt, blijft open.',
      naschrift:'Hoogeweegen was van 1927 tot 1937 moderator. Het corps stuurde in 1937 een bericht over zijn afscheid, twee jaar na de datering van de foto’s.',
      tweede:{id:'GN11219',foto:'archief/GN11219.jpg',detail:[.74,.50,2.1],alt:'Een vaandel van Carolus Magnus bij de stationsklok. Links staat een fotograaf op het plein.'},
      afdrukken:['F52464','F52465'],
      notities:[
        ['Hoogeweegen met de studenten bij de uitgang. De aanleiding is onbekend.','Aankomst van studenten voor een manifestatie.'],
        ['Het corps en zijn moderator voor het station. De aanleiding is onbekend.','Aankomst van studentenvereniging Carolus Magnus.']
      ],
      meer:['De manifestatie · RAN F52464',ran(174380)],
      dossier:[['Op het plein · RAN GN11219',ran(279002)],['De aankomst · RAN F52465',ran(174387)],['Pater Hoogeweegen · RAN GN3477',ran(355322)],['Afscheid · KDC, archief Wijffels, nr. 243','https://kdc-opac.hosting.ru.nl/lijsten/plaatsing/pdf/WIJF.pdf#page=11']]
    },
    {
      id:'F65729', zone:'Vestibule', naam:'Onder de gaanderij', jaar:'1895', bron:ran(265983), maker:'J.G. Kramer, Groningen',
      formaat:[2448,2844], statief:[-5.393,2.241,-8.73975,-111.789,0,.615,32.266,.0527,.2537], aanloop:1,
      lijnen:'de bogen', detail:[.63,.37,2.1], alt:'Staand beeld van de vestibule met hoge bogen, een hanglamp, glas en een tochtportaal.',
      vraag:'Wat hoorde je bij het station op 7 augustus 1894?',
      titel:'Een koor voor het station',
      tekst:'Kijk door de hoge ramen terug naar het plein. Op 7 augustus 1894 kwamen daar rond tien uur zo’n 150 zangers bijeen. Op hun programma stond het Spoorwegfeestlied. Een jaar later legde Kramer deze stille hal vast.',
      extra:'De verslaggever van het Handelsblad blikte ook vooruit naar de optocht van de volgende dag. Een houten locomotief zou weer meerijden. In het model vind je de glazen deuren terug. De feeststoet hoorde bij een andere dag.',
      meer:handelsblad
    },
    {
      id:'F65730', snede:77, zone:'Vestibule', naam:'Voor de loketten', jaar:'1895', bron:ran(210581),
      formaat:[3307,2563], statief:[14.089,2.228,-2.3223,66.656,0,-.06,41.506,.0429,.1324], aanloop:11,
      lijnen:'de zuilen', detail:[.858,.326,3.9], alt:'Twee mannen bij de kaartverkoop. Rechts volgen de bogen de gebogen hoek van de balie.',
      vraag:'Welk dier verstopt zich boven de kaartverkoop?',
      titel:'Een hoorn boven het loket',
      tekst:'Volg de gesneden lijst van het eiken loket naar rechts. Hoog op de zuil krult een ramshoorn. De krant noemt Emile Bourgonjon bij het beeldhouwwerk. Wie deze kop zelf heeft gehakt, weten we niet.',
      extra:'Op deze foto uit 1895 zie je het hout nog goed. In september 1939 versierde men de loketten en pilaren met groene en oranje slingers voor honderd jaar spoor. Zelfs de kaartjesautomaat werd met boompjes uit het zicht gehouden.',
      vervolg:'De krul van de hoorn is op de foto herkenbaar. Voor de oogleden moesten de makers van het model zelf een vorm kiezen.',
      meer:handelsblad, dossier:[['Feest in de hal · PGNC, 20 september 1939',kb('MMRANM02:000034673:mpeg21:a0014')]]
    },
    {
      id:'F45949', snede:80, zone:'Eerste perron', naam:'Bij de bagage', jaar:'1895', bron:ran(364436), maker:'J.G. Kramer, Groningen',
      formaat:[3084,2448], statief:[5.6,2.13,-28.04,-120.7,-.85,-.18,25.99,-.0063,.1647], aanloop:10,
      lijnen:'de spanten', detail:[.735,.56,3.8], alt:'Het perron onder de hoge kap. Aan de rechterwand hangen borden bij de deuren.',
      vraag:'Wat kreeg de onderstationschef na 43 jaar bij het spoor?',
      titel:'Een stoel voor Van Oosterum',
      tekst:'Volg de borden langs de gevel. Voorbij AFGIFTE BAGAGE en TELEGRAAF vind je STATIONSCHEF. Veertig jaar na deze foto nam onderstationschef A. T. van Oosterum afscheid. Zijn collega’s kwamen bijeen in de wachtkamer eerste klasse. Hij kreeg een fauteuil.',
      extra:'Op 31 oktober 1935 schreef de krant dat Van Oosterum bij zijn afscheid zestig was. Hij had toen 43 jaar bij het spoor gewerkt. Onder de sprekers waren ook de douanebeambten, die hem op het station dagelijks tegenkwamen.',
      vervolg:'Kramer fotografeerde deze rij deuren in 1895. Aan de bagageafhandeling veranderde daarna nog van alles. In 1923 kondigde de krant aan dat er op dit perron een depot zou komen waar reizigers hun koffers in bewaring konden geven.',
      meer:['Afscheid · PGNC, 31 oktober 1935',kb('MMRANM02:000035743:mpeg21:a0004')],
      dossier:[['Bagagedepot · PGNC, 9 augustus 1923',kb('MMRANM02:000023830:mpeg21:a0004')]]
    },
    {
      id:'HUA154648', snede:74, zone:'Eerste perron', naam:'Boven de tunneltrap', jaar:'1918–1923', bron:hua, archief:'Het Utrechts Archief', nummer:'154648',
      formaat:[1691,1179], statief:[-17.66,1.96,-18.61,-82.1,1.5,.26,57.58], aanloop:12,
      lijnen:'de dakranden', detail:[.39,.63,1.77], alt:'Donkere perronkap met lichte glasstroken, een bank en een reclamebord voor A. Driessen bij de trap.',
      vraag:'Hoe vond de politie een deel van de buit uit de wachtkamer terug?',
      titel:'Chocolade en een slapende man',
      tekst:'Bij de trap adverteert A. Driessen met chocolade voor 7½ cent per reep. Jaren later verdwenen er uit de stationswachtkamer sigaren, chocolade, bonbons en drank. Vlak bij het station vond de politie een slapende man met spullen uit de wachtkamer.',
      extra:'De foto is van 1918–1923. Het bericht over de diefstal verscheen op 1 februari 1935. Het merk van de gestolen chocolade staat er niet bij. Of de reclame toen nog boven de trap hing, weten we evenmin. Daarom bleef het bord weg uit het model.',
      vervolg:'De tunnel zelf vind je er wel. Via die trap kon je al in 1894 het andere perron bereiken zonder de sporen over te steken.',
      meer:['Inbraak · Dagblad van Noord-Brabant, 1 februari 1935',kb('MMKB23:001976027:mpeg21:a00075')],
      dossier:[handelsblad]
    },
    {
      id:'F65728', snede:75, zone:'Eerste perron', naam:'Aan het einde van de kap', jaar:'1893–1894', bron:ran(241553),
      formaat:[3204,2268], statief:[-57.15,2.15,-27.73,-106.15,-1.15,.61,43.56,.011,.0521], aanloop:0,
      lijnen:'de kapspanten', detail:[.823,.39,4.7], alt:'Het eerste perron met de trap naar de tunnel links en rechts de gevel van de wachtkamers.',
      vraag:'Waar lunchten Wilhelmina en Juliana na de opening van de Waalbrug?',
      titel:'Koninklijk bezoek aan tafel',
      tekst:'Kijk rechts langs de gevel naar het bord van de restauratie. Op 16 juni 1936, na de opening van de Waalbrug, lunchten koningin Wilhelmina en prinses Juliana hier in de stationsrestauratie. Daarna reden ze door de versierde stad.',
      extra:'Deze foto is ruim veertig jaar ouder dan het bezoek. Wie in 1894 vanuit de hal naar de restauratie wilde, moest eerst het perron op. Volg de wand en zoek ook de borden voor de wachtkamer en de damessalon.',
      meer:['Koninklijk bezoek · Twentsche Courant, 16 juni 1936',kb('MMSAEN02:000943050:mpeg21:a00008')],
      dossier:[handelsblad]
    }
  ];
  window.Fotoplekken = plekken.map((p,i)=>{
    const [x,y,z,hoek,helling,rol,mm,sx=0,sy=0]=p.statief, rad=Math.PI/180;
    const instelling=p.archief?'HUA':'RAN';
    const nummer=p.nummer||p.id;
    return {archief:'Regionaal Archief Nijmegen',maker:'Maker niet vermeld',soort:'Foto',...p,nr:i+1,nummer,instelling,
      foto:'archief/'+p.id+'.jpg',bronnen:[[instelling+' · '+nummer,p.bron],p.meer].filter(b=>b?.[1]),
      oog:[x,y,z],yaw:hoek*rad,pitch:helling*rad,rol:rol*rad,lens:mm/36,x:sx,y:sy,ratio:p.formaat[0]/p.formaat[1]};
  });
})();
