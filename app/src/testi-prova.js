/* Testi delle tre scene di prova: vengono dai fascicoli delle lezioni, parola per parola dove c'è «».
   Nel monastero: con c e f la frase della Regola; dove la Regola non parla (copisti, scuole, giardino delle erbe) il testo lo dice. */
export const LUNE_NOTTI = [
  { t: 0, b: "7", g: "7 gennaio 1610", x: "Accanto al pianeta, «tre stelle piccole ma luminosissime», in linea retta. Galileo le prende per stelle fisse." },
  { t: 1, b: "8", g: "8 gennaio 1610", x: "Le tre stelline sono «tutte a occidente rispetto a Giove». Qui nasce il dubbio." },
  { t: 2, b: "9", g: "9 gennaio 1610", x: "Galileo aspetta «con gran desiderio». Ma ci sono le nuvole.", nuvole: true },
  { t: 3, b: "10", g: "10 gennaio 1610", x: "Due stelline sole, entrambe a oriente. La terza, pensa, è nascosta dietro il pianeta." },
  { t: 4, b: "11", g: "11 gennaio 1610", x: "Ancora due, ma le distanze sono cambiate. Non si è mosso Giove: si sono mosse le stelle." },
];
const REGOLA = "Regola di san Benedetto";
export const LUOGHI = [
  { id: "chiesa", n: "La chiesa", x: "I monaci ci entrano sette volte al giorno, e una volta nel cuore della notte.", c: "All'opera di Dio non si anteponga nulla.", f: REGOLA + ", 43" },
  { id: "campi", n: "I campi e l'orto", x: "La ragione che Benedetto dà non è il raccolto: è l'anima.", c: "L'ozio è nemico dell'anima.", f: REGOLA + ", 48" },
  { id: "officine", n: "Il mulino e le officine", x: "Chi promette di restare deve trovare lì dentro tutto ciò di cui si vive.", c: "Se è possibile, il monastero sia costruito in modo tale da avere entro le sue mura tutto quanto è necessario: acqua, mulino, orto e officine.", f: REGOLA + ", 66" },
  { id: "libri", n: "I libri", x: "La Regola vuole la lettura ogni giorno e, in Quaresima, un libro a testa dalla biblioteca. Di monaci che copiano non parla: ma un monastero che legge ogni giorno deve anche scrivere, e col tempo gli serve una stanza per copiare, lo scriptorium." },
  { id: "scuola", n: "La scuola", x: "Chi deve leggere per tutta la vita deve prima imparare a leggere. Ma la scuola non nasce solo dalla Regola: Carlo Magno comanda di aprirne una in tutti i monasteri." },
  { id: "infermeria", n: "L'infermeria", x: "Chi resta in una casa per tutta la vita, in quella casa si ammala e invecchia.", c: "La cura dei fratelli malati sia posta al di sopra di ogni altra preoccupazione.", f: REGOLA + ", 36" },
  { id: "erbe", n: "Il giardino delle erbe", x: "Viene dalla pianta di San Gallo: sta accanto all'infermeria, per coltivare le piante medicinali. Tre secoli prima la Regola chiedeva, per i malati, un locale a parte e un monaco attento che li assistesse." },
  { id: "foresteria", n: "La foresteria", x: "Gli ospiti, in un monastero, «non mancano mai».", c: "Soprattutto ci si preoccupi di ricevere bene i poveri e i pellegrini…", f: REGOLA + ", 53" },
  { id: "porta", n: "La porta", x: "Il portinaio deve stare lì accanto, perché «chi arriva trovi sempre qualcuno pronto a rispondere» (Regola, 66)." },
];
