"""Mede quanto cada radical conserva o sentido original nos caracteres do HSK 1–6.

Entradas: listas do HSK 2.0 (níveis 1 a 6) e o dicionário Make Me a Hanzi.
Saída: analises/planilhas/radicais_consistencia.xlsx (abas LEIA-ME, Resumo,
Caracteres, Campos), com o Resumo em fórmulas COUNTIFS sobre as outras abas.

Regras:
- Universo: todo caractere distinto que aparece em alguma palavra do HSK 2.0,
  níveis 1 a 6. O nível do caractere é o da primeira palavra em que aparece.
- Radical: o campo "radical" do Make Me a Hanzi (radical de dicionário). As
  formas variantes viram uma família só (亻+人, 扌+手, 氵+水, 忄+心, 衤+衣,
  纟+糸, 讠+言, 钅+金, 饣+食, 灬+火, ⺼+月, 王+玉, ⻊+足, 礻+示, 刂+刀).
- Papel etimológico (campo "etymology"): "semântico" quando o caractere é
  形声 e a família do radical está no componente semântico; "fonético" quando
  está só no fonético; "ideográfico" quando é 会意 e o radical aparece na
  decomposição; "próprio radical" quando o caractere é o radical; o resto é
  "só classificação" (o radical serve só para achar o caractere no dicionário).
- Sentido conservado (julgamento codificado): a definição moderna do
  caractere (campo "definition", em inglês) contém alguma palavra do campo
  semântico do radical (aba Campos). A palavra casa inteira, com sufixo
  opcional (-s, -es, -ed, -d, -ing, -er, -ers, -y). Só entram as famílias com
  campo semântico definido e pelo menos dez caracteres no HSK 1–6.
- Segundo sentido, em camadas, só para o que não casou com o campo principal
  (aba Campos): (2) outra origem com o mesmo desenho, como 月 lua × ⺼ carne,
  大 pessoa em pé, 王 rei × 玉 jade, 曰 dizer dentro de 日; (3) forma
  tradicional: o caractere foi simplificado e o radical atual substituiu outra
  peça (決 → 决, 氵 virou 冫; 鬧 → 闹, 鬥 virou 门); conta quando a definição
  casa com o campo do radical antigo; a forma tradicional vem do alinhamento
  das palavras simplificado × tradicional da lista drkameleon; (4) sentido
  derivado consolidado do próprio radical (纟 fio → ligação, ordem; 贝
  concha → valor). A camada 4 é a mais solta.
- Limite: casar palavra em inglês é uma aproximação. Um caractere pode ter o
  sentido ligado ao radical por metáfora (清 "claro" ← água limpa) e não
  casar, ou casar por acaso. Os exemplos na aba Caracteres permitem conferir.

Uso: <python do venv> analises/scripts/05_consistencia_radicais.py
"""
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PLANILHAS, Log, conferir_brutos  # noqa: E402

from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font, PatternFill  # noqa: E402
from openpyxl.utils import get_column_letter  # noqa: E402

SAIDA = PLANILHAS / "radicais_consistencia.xlsx"
FONTE = "Arial"
AZUL, ROXO, PRETO, VERDE = "0000FF", "7030A0", "000000", "008000"
F_CAB = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
FILL_CAB = PatternFill("solid", fgColor="404040")
PCT = "0.0%"
MIN_CARACTERES = 10

VARIANTES = {"人": "亻", "手": "扌", "水": "氵", "心": "忄", "衣": "衤", "糸": "纟", "言": "讠",
             "金": "钅", "食": "饣", "火": "灬", "月": "⺼", "玉": "王", "⻊": "足", "示": "礻", "刀": "刂",
             # formas tradicionais dos radicais simplificados (para a camada da simplificação)
             "糹": "纟", "釒": "钅", "貝": "贝", "頁": "页", "車": "车", "飠": "饣", "門": "门", "馬": "马",
             "訁": "讠", "犬": "犭", "炏": "灬", "見": "见", "鳥": "鸟", "竹": "⺮", "艸": "艹", "辵": "辶",
             "阜": "阝", "邑": "阝", "攴": "攵", "冰": "冫", "肉": "⺼"}
NOME_FAMILIA = {"亻": "亻 人", "扌": "扌 手", "氵": "氵 水", "忄": "心 忄", "衤": "衣 衤", "纟": "纟 糸",
                "讠": "讠 言", "钅": "钅 金", "饣": "饣 食", "灬": "火 灬", "⺼": "月 ⺼", "王": "王 玉",
                "足": "足 ⻊", "礻": "礻 示", "刂": "刂 刀"}


def familia(r: str) -> str:
    return VARIANTES.get(r, r)


# Campo semântico de cada família: (rótulo em português, palavras em inglês).
CAMPOS = {
    "衤": ("roupa", "cloth clothes clothing garment dress shirt coat jacket sleeve sock stocking trouser pants "
                    "skirt robe gown wear lining underwear pocket quilt apparel attire costume collar button "
                    "tailor sew naked bare hem sweater vest blouse uniform outfit wrap"),
    "亻": ("pessoa", "person people man men human someone somebody he him she her they them we us you "
                     "individual oneself guest servant official fellow friend companion partner worker "
                     "citizen population elder immortal buddha guy personnel staff master emperor "
                     "chief hero adult ancestor follower"),
    "扌": ("mão", "hand hold grasp grab pull push hit strike beat carry lift raise throw toss pick pinch press "
                  "rub touch catch clap wave wipe sweep tie hug embrace dig scratch squeeze shake pat knock "
                  "point fold insert pluck tear rip twist hang support finger palm fist grip seize snatch "
                  "drag haul poke stir scoop grab take hold tap flick fling pound bind pick arrest grope "
                  "hold handle manipulate massage pinch knead tug wring"),
    "口": ("boca, voz", "mouth eat drink speak say call shout cry sing song sound voice taste sip blow bite "
                        "swallow spit kiss sigh laugh roar bark chirp whistle yell ask tell order command chew "
                        "lick suck cough breath breathe sob groan murmur mutter cheer particle interjection "
                        "exclamation exclamatory onomatopoeia hum sniff talk lips tongue throat question "
                        "scold"),
    "氵": ("água", "water river sea ocean lake stream flow wet wash bathe bath swim float sink drown soak pour "
                   "drip drop liquid juice soup oil wine alcohol tear sweat wave tide flood pond pool steam "
                   "vapor fluid damp moist mud shore harbor port ferry deep shallow turbid muddy overflow "
                   "spill splash boil bubble foam spray rain rinse leak drain thirst sail irrigate ink "
                   "marsh swamp creek brook spring beach bay gulf canal ditch flush wade tide dew current "
                   "dissolve clean cleanse pure"),
    "木": ("árvore, madeira", "tree wood wooden timber plank board branch root forest grove plant fruit peach "
                              "plum pine willow cotton table chair desk bed shelf stick pole rod club bar frame "
                              "beam pillar post column mast cup comb chess box case chest cabinet coffin bridge "
                              "oar paddle handle mallet ladder fence rack trunk bough twig orange cherry maple "
                              "cedar bamboo mould mold loom stem leaf"),
    "讠": ("fala", "speak say talk speech word words language tell discuss debate argue praise criticize ask "
                   "inquire request invite read recite poem poetry verse lecture teach instruct translate "
                   "explain comment lie deceive slander promise vow oath sue confess persuade chat call "
                   "interview visit admonish advise counsel narrate story lesson class remark dialect "
                   "sentence phrase verbal oral announce report"),
    "辶": ("caminhar, movimento", "walk go move travel road path way journey pass cross advance retreat return "
                                  "come arrive reach leave depart escape flee chase pursue follow send transport "
                                  "deliver meet welcome greet fast quick slow far distant near approach enter "
                                  "exit run roam wander stroll lead guide continue through via transmit carry "
                                  "convey visit tour avoid evade circle detour excursion migrate"),
    "艹": ("planta", "grass plant herb flower blossom leaf leaves vegetable tea medicine drug sprout bud seed weed "
                     "reed garden moss mushroom fruit banana grape apple lotus lily orchid chrysanthemum rush "
                     "straw hay tobacco garlic onion ginger potato bean bloom grow wither withered fragrant "
                     "fragrance shrub bush vine crop green vegetation"),
    "纟": ("fio, seda", "silk thread string cord rope line yarn fiber fibre textile weave knit spin sew tie knot "
                        "bind fasten net web cloth fabric cotton wool ribbon band belt rein embroidery link "
                        "connect continue knit tangle entangle braid stitch seam wrap twine strand spool "
                        "spindle loom tassel coil"),
    "⺼": ("corpo, carne", "body flesh meat muscle skin bone organ liver lung heart stomach belly abdomen "
                          "intestine kidney gall chest breast back shoulder arm leg thigh knee face cheek lip "
                          "brain fat swell swollen pulse vein artery gland navel womb embryo limb waist "
                          "armpit elbow neck throat gut obese bowel tissue spine physique fatty plump"),
    "土": ("terra", "earth soil dirt ground land field dust mud clay sand wall dam dike mound hill pit grave tomb "
                    "altar foundation base site place area region territory city fortress castle block brick "
                    "tile pagoda tower fill bury pile terrain slope bank embankment yard courtyard plain "
                    "square plaza"),
    "日": ("sol, tempo", "sun day daytime daylight light bright dark dawn morning evening night dusk time season "
                         "spring summer autumn winter early late today yesterday tomorrow week era period hour "
                         "warm hot heat sunny shine illuminate glow shadow dim obscure sunshine weather noon "
                         "afternoon sunset sunrise clear brilliant clock age dynasty"),
    "忄": ("coração, sentimento", "heart mind feel feeling emotion emotional thought think consider intend "
                                  "intention will wish hope want desire love hate fear afraid worry anxious "
                                  "angry anger sad grief sorrow happy joy glad pleased delight regret shame "
                                  "ashamed guilty sincere loyal respect patient calm alarm panic frighten "
                                  "surprise memory remember recall forget understand realize aware conscious "
                                  "mood temper spirit lazy careful cautious sympathy pity mercy compassion "
                                  "kindness virtue grudge resent envy jealous suspect doubt believe nervous "
                                  "comfort console tolerate endure forgive lonely bored dread terror care "
                                  "concern interest ambition aspiration motive attitude purpose sentiment "
                                  "passion affection idea opinion meaning sense mental psychological "
                                  "cheerful pleasant pleasure contented annoyed irritated sorry"),
    "女": ("mulher", "woman women female girl lady wife mother mom mum sister daughter aunt grandmother granny "
                     "bride maiden concubine queen princess empress marry marriage wedding pregnant pregnancy "
                     "beautiful pretty charm charming graceful jealous envy prostitute nanny maid she her "
                     "matchmaker feminine madam miss niece"),
    "阝": ("colina, cidade", "hill mound slope city town village district region country state county capital "
                             "suburb wall steps stairs border frontier barrier obstruct fall descend ascend "
                             "steep danger dangerous dike embankment fort fortress land terrain"),
    "宀": ("telhado, casa", "house home room roof hall palace temple residence dwelling live reside lodge stay "
                            "guest inn hotel building shelter chamber interior family household safe safety "
                            "peace peaceful settle store treasure office official space universe dormitory "
                            "accommodation host"),
    "贝": ("concha, dinheiro", "money wealth wealthy rich poor cash coin currency price cost pay buy sell "
                               "trade commerce business merchant goods commodity treasure valuable precious "
                               "expensive cheap debt loan borrow lend rent tax fee charge bribe gift present "
                               "donate contribute reward award prize bet gamble profit loss capital asset "
                               "property fortune account bill invoice earn spend waste wage salary credit "
                               "deposit savings shell purchase finance financial tribute"),
    "钅": ("metal", "metal gold silver copper iron steel tin lead zinc aluminum aluminium needle nail pin bell "
                    "clock watch coin money mirror lock key knife blade saw hoe sword chain pot pan wok tool "
                    "wire screw drill hammer mine ore cast forge smelt sharp cash bank mineral"),
    "灬": ("fogo", "fire flame burn blaze cook roast bake fry boil stew steam smoke ash coal charcoal lamp lantern "
                   "light candle torch heat hot warm explode explosion burst firework cooking scorch bright "
                   "brilliant shine glow melt ripe cooked toast grill flash spark blaze"),
    "目": ("olho", "eye eyes see look watch view observe gaze stare glance blink sleep blind vision sight "
                   "eyebrow eyelid pupil glare peep peek wink examine inspect supervise visible visual witness "
                   "squint nap doze"),
    "刂": ("faca", "knife blade sword cut carve chop slice split divide separate sharp edge engrave scrape shave "
                   "peel pierce stab kill punish punishment penalty sentence sculpt trim"),
    "⺮": ("bambu", "bamboo basket box chopstick chopsticks pole flute pipe tube case cage fence sieve raft brush "
                   "pen register ledger document booklet notebook slip strip arrow mat tally"),
    "足": ("pé", "foot feet leg step walk run jump leap hop kick stamp trample tread stumble trip kneel dance "
                 "track trail trace road path distance follow chase pace stride toe heel ankle sole skip "
                 "jog stagger"),
    "石": ("pedra", "stone rock mineral gravel pebble boulder cliff marble jade brick tile grind mill crush smash "
                    "break broken hard solid firm reef ore carbon sulfur crag porcelain magnet"),
    "禾": ("grão, cereal", "grain rice crop harvest cereal wheat millet seed seedling sow plant farm farming "
                          "field autumn tax grow stalk straw ear paddy"),
    "广": ("abrigo, construção", "house building shed store shop storehouse warehouse granary kitchen temple "
                                 "shrine hall office court yard seat bed shelter room hut cottage residence "
                                 "mansion palace"),
    "疒": ("doença", "sick sickness ill illness disease ailment pain painful ache sore wound scar fever plague "
                     "epidemic cancer insane crazy mad paralysis itch itchy tired weary exhausted fatigue "
                     "emaciated cure heal therapy symptom ulcer tumor malaria disorder injury lame mania"),
    "巾": ("pano", "cloth towel napkin handkerchief kerchief scarf turban cap hat flag banner curtain screen tent "
                   "sail sheet fabric apron band belt veil mat rag"),
    "页": ("cabeça", "head face forehead chin neck nape crown top cheek brow nod skull jaw"),
    "犭": ("animal", "dog animal beast wolf fox cat lion monkey ape pig boar hog hunt hunting hunter wild fierce "
                     "savage crazy mad prey panda tiger bear"),
    "彳": ("caminho, andar", "walk step go road path street way move travel follow pursue march wander "
                            "linger journey"),
    "山": ("montanha", "mountain hill peak summit ridge cliff rock cave valley slope island isle range high lofty "
                      "steep crag gorge canyon"),
    "力": ("força", "strength strong power powerful force effort labor labour work toil exert strive endeavor "
                    "endeavour diligent brave courage bold encourage urge aid help assist energy vigor "
                    "vigour mighty"),
    "车": ("veículo", "vehicle car cart carriage chariot wheel axle track rail train bus truck transport drive "
                      "ride load convey turn revolve roll rotate"),
    "饣": ("comida", "food eat meal dine dinner lunch breakfast feed cook bread cake biscuit dumpling noodle bun "
                     "drink hungry starve full satiated famine hunger restaurant snack beverage rice pastry "
                     "beverage cuisine dish"),
    "冫": ("gelo, frio", "ice frost frozen freeze cold cool chilly winter snow thaw melt icy freezing"),
    "田": ("campo cultivado", "field farm land plot cultivate plow plough till agriculture boundary border limit "
                              "area region territory crop farmland"),
    "雨": ("chuva, clima", "rain snow cloud fog mist dew frost hail thunder lightning storm weather drizzle "
                           "shower sleet damp wet rainy snowy"),
    "门": ("porta", "door gate entrance gateway doorway threshold open close shut lock bolt"),
    "米": ("arroz, grão", "rice grain flour meal millet food sugar cake powder granule particle sticky "
                          "porridge gruel grain kernel"),
    "虫": ("inseto, bicho", "insect worm bug snake serpent reptile mosquito fly flies ant bee butterfly moth "
                            "cricket cicada spider silkworm frog toad shrimp crab clam shell oyster snail egg "
                            "honey wax shrimp prawn"),
    "马": ("cavalo", "horse pony ride riding gallop steed mount donkey mule camel saddle rein"),
    "酉": ("bebida fermentada", "wine alcohol alcoholic liquor spirit brew ferment fermented vinegar sauce "
                                "drunk intoxicated acid sour beer"),
    "囗": ("cercado", "enclosure enclose surround circle round prison jail country nation kingdom garden park "
                      "fence encircle besiege trap"),
    "王": ("jade", "jade gem jewel pearl precious treasure crystal agate ring play ball glass"),
    "欠": ("sopro, boca aberta", "breath yawn sigh sing song blow gasp cough cry laugh cheer owe"),
    "穴": ("caverna, buraco", "cave hole hollow pit den burrow cavern window empty pierce penetrate through "
                              "opening"),
    "耳": ("orelha", "ear hear hearing listen sound deaf"),
    "皿": ("recipiente", "dish plate bowl basin vessel container cup box tray lid cover pot"),
    "走": ("andar, correr", "walk run go move leave leap jump rush hurry overtake surpass rise chase"),
    "立": ("ficar de pé", "stand standing erect upright establish"),
    "子": ("criança", "child children son kid baby infant offspring descendant young boy girl"),
    "大": ("grande", "big large great huge vast tall giant enormous immense"),
    "礻": ("divindade, ritual", "god deity spirit ghost sacrifice worship pray prayer bless blessing fortune "
                               "luck auspicious omen ritual rite ceremony ancestor ancestral temple divine holy "
                               "sacred taboo happiness"),
    "攵": ("bater, agir", "strike beat hit tap rap knock attack punish teach command govern rule administer "
                         "defeat"),
    "戈": ("arma, guerra", "spear lance halberd weapon war battle fight combat army soldier attack kill conquer "
                          "defend guard"),
    "尸": ("corpo, moradia", "corpse body buttocks butt hip tail house room residence dwell dwelling reside "
                             "roof shoe"),
}


def regex_campo(palavras: str) -> re.Pattern:
    alts = "|".join(sorted({re.escape(p) for p in palavras.split()}, key=len, reverse=True))
    return re.compile(rf"\b(?:{alts})(?:s|es|ed|d|ing|er|ers|y)?\b", re.I)


def papel(info: dict, fam: str) -> str:
    c = info["character"]
    if familia(c) == fam:
        return "próprio radical"
    et = info.get("etymology") or {}
    tipo = et.get("type")
    tem = lambda s: any(familia(x) == fam for x in (s or ""))  # noqa: E731
    if tipo == "pictophonetic":
        if tem(et.get("semantic")):
            return "semântico"
        if tem(et.get("phonetic")):
            return "fonético"
        return "só classificação"
    if tipo == "ideographic" and tem(info.get("decomposition")):
        return "ideográfico"
    return "só classificação"


# ---------------------------------------------------------------------------
# Camada 2: outra origem com o mesmo desenho (dois radicais antigos que viraram
# uma forma só). Fontes: Wikipedia, "Radical 130" (月 lua × ⺼ carne × 舟 barco);
# "Chinese character radicals" (阝 à esquerda = 阜 colina, à direita = 邑
# cidade, já somados no campo principal); 説文解字 (大 "象人形", 王 × 玉,
# 亼 "三合也", 力 = arado, 曰 "詞也", 辛 = cinzel de punição).
OUTRA_ORIGEM = {
    "⺼": ("月 lua (e 舟 barco)", "moon lunar month night bright brightness clear hope expect gaze "
                                "dawn morning period phase boat ship"),
    "王": ("王 rei", "king royal ruler monarch emperor reign prince realm"),
    "日": ("曰 dizer", "say speak said call called named word"),
    "大": ("大 pessoa em pé", "person people man men husband master adult guy rush dash flee squeeze "
                           "clip wife lady"),
    "亻": ("亼 tampa, reunir (só 人 em cima)", "lid cover close join combine fit unite gather meet meeting assemble together "
                             "all union whole"),
    "口": ("口 abertura, objeto", "opening hole entrance exit gap orifice vessel article item product goods "
                                "container"),
    "力": ("力 arado", "plough plow farm farming farmer field till male"),
    "灬": ("patas ou cauda de animal", "bear swallow bird paw claw leg legs tail"),
    "立": ("辛 cinzel, punição", "slave servant punish punishment crime criminal guilt"),
}

# Camada 3: radicais que só existem na forma tradicional (o caractere foi
# simplificado e perdeu ou trocou o radical). Campo usado quando a família
# tradicional não tem campo principal acima.
CAMPOS_EXTRA = {
    "隹": ("pássaro", "bird birds fowl chick sparrow pheasant fly wing single classifier"),
    "鬥": ("luta", "fight fighting quarrel struggle noisy noise disturb stir tumult brawl"),
    "见": ("ver", "see look view observe visit meet watch perceive close intimate relative"),
    "音": ("som", "sound noise echo music tone voice ring"),
    "骨": ("osso", "bone skeleton body dirty filthy"),
    "髟": ("cabelo", "hair beard moustache mustache loose relax slack whisker"),
    "黑": ("preto", "black dark dot spot point stain ink"),
    "羽": ("pena, asa", "feather wing fly flap practice exercise habit learn"),
    "行": ("rua, ir", "walk road street go move art skill technique method rush charge collide alley"),
    "夕": ("noite", "evening night dusk dream many partner companion"),
    "曰": ("dizer", "say speak said call named meet gather assemble meeting"),
    "斤": ("machado", "axe cut chop break"),
    "殳": ("bater com vara", "strike beat hit kill"),
    "缶": ("jarro", "jar pot jug vessel pottery urn"),
    "血": ("sangue", "blood bloody smear slander"),
    "罒": ("rede", "net curse scold abuse"),
    "風": ("vento", "wind blow gale storm"),
    "牛": ("boi", "ox cow cattle lead pull drag"),
    "谷": ("vale", "valley gorge stream ravine"),
    "生": ("nascer, viver", "life live alive revive birth born"),
    "皿": ("recipiente", "dish plate bowl basin vessel container cup"),
    "龍": ("dragão", "dragon huge enormous"),
    "匚": ("caixa", "box chest container collect gather converge"),
    "疒": ("doença", "cure heal recover sick illness"),
    "見": ("ver", "see look view observe visit"),
}

# Camada 4: sentido derivado consolidado do próprio radical (a ideia
# original se estendeu e o caractere herdou a extensão). É a camada mais
# solta: confira os exemplos na aba Caracteres antes de citar.
DERIVADO = {
    "亻": ("ações e condições humanas", "live dwell do make work act body believe trust letter rest wait rely "
                                       "depend position place seat represent replace substitute serve "
                                       "service use employ protect imitate copy hurt injure value price "
                                       "remain lean"),
    "纟": ("ligação, ordem, tingimento", "connect link join continue continuation succeed sequence order rank "
                                       "grade level end final finish unify system organize series agree "
                                       "agreement restrain restrict tie red green purple crimson scarlet "
                                       "practice drill pass through"),
    "贝": ("valor, dívida", "value worth noble honor honour responsibility duty owe win lose defeat compete "
                          "competition"),
    "禾": ("medida, ordem", "measure weigh second degree procedure process journey rule regulation order "
                          "category subject branch accumulate private"),
    "攵": ("agir, fazer acontecer", "cause make do act change alter govern administer teach education school "
                                  "collect gather release free count number dare effect"),
    "扌": ("ação da mão", "find seek receive accept exchange choose select protect guard manage arrange report"),
    "页": ("movimento da cabeça", "lead leader collar care look regard obey smooth follow pause bow kowtow "
                                "item neck nape"),
    "讠": ("o que se faz falando", "recognize acknowledge record remember note test try examine thank thanks "
                                 "yield concede admit who"),
    "辶": ("percurso, alcance", "edge side border select choose connect join link suit suitable appropriate "
                              "create make everywhere violate disobey this time"),
    "宀": ("o que fica sob o teto", "contain capacity wide broad spacious lodge entrust secret hidden real "
                                   "solid suitable appropriate fixed complete"),
    "彳": ("conduta", "virtue moral morality conduct behavior behaviour law rule discipline wait obtain get "
                     "treat"),
    "女": ("bom, clã", "good fine wonderful clever surname clan obey begin beginning"),
    "木": ("raiz, base, estrutura", "root origin basis basic machine model pattern sample strip item standard "
                                   "examine check"),
    "艹": ("cultivo, vegetação", "art skill cultivate bitter flourish glory prosper fall drop"),
    "土": ("massa de terra", "piece lump chunk sit seat firm solid hard increase add garbage rubbish trash"),
    "刂": ("corte, divisão", "rule law regulation judge decide row column line rank brush plan mark"),
    "门": ("vão, intervalo", "between interval space room gap among"),
}


def main():
    log = Log(__file__)
    ids = ["makemeahanzi", "drkameleon"] + [f"hsk{n}" for n in range(1, 7)]
    brutos = conferir_brutos(ids)
    for i in ids:
        log.entrada(brutos[i])

    nivel, palavras = {}, defaultdict(list)
    for n in range(1, 7):
        for w in json.loads(brutos[f"hsk{n}"].read_text(encoding="utf-8")):
            for c in w["hanzi"]:
                nivel.setdefault(c, n)
                if len(palavras[c]) < 4 and w["hanzi"] not in palavras[c]:
                    palavras[c].append(w["hanzi"])
    mm = {}
    for linha in brutos["makemeahanzi"].read_text(encoding="utf-8").splitlines():
        d = json.loads(linha)
        mm[d["character"]] = d
    faltam = [c for c in nivel if c not in mm]
    log.linha(f"Caracteres distintos no HSK 1–6: {len(nivel)} (sem verbete no Make Me a Hanzi: {len(faltam)})")

    # forma tradicional: alinhamento caractere a caractere das palavras da lista drkameleon
    trad = defaultdict(Counter)
    for w in json.loads(brutos["drkameleon"].read_text(encoding="utf-8")):
        s = w["simplified"]
        for f in w.get("forms", []):
            t = f["traditional"]
            if len(t) == len(s):
                for a, b in zip(s, t):
                    if a != b:
                        trad[a][b] += 1

    fam_de = {c: familia(mm[c]["radical"]) for c in nivel if c in mm}
    total_fam = Counter(fam_de.values())
    analisadas = [f for f in CAMPOS if total_fam[f] >= MIN_CARACTERES]
    sem_campo = [f"{f} ({k})" for f, k in total_fam.most_common() if k >= MIN_CARACTERES and f not in CAMPOS]
    log.linha(f"Famílias com ≥{MIN_CARACTERES} caracteres e campo semântico: {len(analisadas)}")
    log.linha(f"Famílias com ≥{MIN_CARACTERES} caracteres deixadas de fora (sem campo de sentido): {', '.join(sem_campo)}")
    rx_pri = {f: regex_campo(v[1]) for f, v in CAMPOS.items()}
    rx_ext = {f: regex_campo(v[1]) for f, v in CAMPOS_EXTRA.items()}
    rx_out = {f: regex_campo(v[1]) for f, v in OUTRA_ORIGEM.items()}
    rx_der = {f: regex_campo(v[1]) for f, v in DERIVADO.items()}

    CAMADAS = ["principal", "outra origem", "forma tradicional", "sentido derivado", "nenhuma"]
    linhas = []
    for c in sorted(nivel, key=lambda x: (nivel[x], x)):
        f = fam_de.get(c)
        if f not in analisadas:
            continue
        info = mm[c]
        defin = info.get("definition", "")
        trads = [t for t, _ in trad[c].most_common() if t in mm]
        trad_fams = [(t, familia(mm[t]["radical"])) for t in trads]
        camada, termo, detalhe = "nenhuma", "", ""
        if m := rx_pri[f].search(defin):
            camada, termo = "principal", m.group(0)
        elif f in rx_out and (f != "亻" or info["radical"] == "人") and (m := rx_out[f].search(defin)):
            camada, termo, detalhe = "outra origem", m.group(0), OUTRA_ORIGEM[f][0]
        else:
            for t, ft in trad_fams:
                # só vale se o radical atual SUBSTITUIU a peça antiga: se a forma
                # tradicional já tinha o radical atual (問 tem 門), ele não mudou de papel
                if ft == f or any(familia(x) == f for x in mm[t].get("decomposition", "")):
                    continue
                rx = rx_pri.get(ft) or rx_ext.get(ft)
                if rx and (m := rx.search(defin)):
                    rot = (CAMPOS.get(ft) or CAMPOS_EXTRA[ft])[0]
                    camada, termo, detalhe = "forma tradicional", m.group(0), f"{t}: radical {ft} ({rot})"
                    break
            if camada == "nenhuma" and f in rx_der and (m := rx_der[f].search(defin)):
                camada, termo, detalhe = "sentido derivado", m.group(0), DERIVADO[f][0]
        linhas.append({"c": c, "nivel": nivel[c], "radical": info["radical"], "fam": f, "papel": papel(info, f),
                       "def": defin, "trad": "、".join(f"{t}({ft})" for t, ft in trad_fams),
                       "camada": camada, "termo": termo, "detalhe": detalhe,
                       "palavras": "、".join(palavras[c])})

    # ---------- planilha ----------
    wb = Workbook()
    ws = wb.active
    ws.title = "LEIA-ME"
    ws.column_dimensions["A"].width = 120
    texto = [l.strip() for l in (__doc__ or "").splitlines()]
    texto += ["", "Azul: copiado da fonte. Roxo: derivado pelo script pelas regras acima. Preto: fórmula. "
                  "Verde: valor trazido de outra aba.",
              f"Gerado em {datetime.now():%Y-%m-%d %H:%M} por analises/scripts/05_consistencia_radicais.py"]
    for i, t in enumerate(texto, 1):
        ws.cell(i, 1, t).font = Font(name=FONTE, size=10)

    def cab(ws_, titulos, larguras):
        for j, (t, w) in enumerate(zip(titulos, larguras), 1):
            cel = ws_.cell(1, j, t)
            cel.font, cel.fill = F_CAB, FILL_CAB
            cel.alignment = Alignment(wrap_text=True, vertical="center")
            ws_.column_dimensions[get_column_letter(j)].width = w

    wc = wb.create_sheet("Caracteres")
    cab(wc, ["Caractere", "Nível HSK", "Radical", "Família", "Papel etimológico", "Definição (Make Me a Hanzi)",
             "Forma tradicional (radical)", "Camada que casou", "Termo que casou", "Sentido usado",
             "Palavras do HSK (até 4)"], [10, 9, 8, 9, 18, 50, 18, 18, 16, 34, 30])
    for i, r in enumerate(linhas, 2):
        vals = [(r["c"], AZUL), (r["nivel"], ROXO), (r["radical"], AZUL), (r["fam"], ROXO), (r["papel"], ROXO),
                (r["def"], AZUL), (r["trad"], AZUL), (r["camada"], ROXO), (r["termo"], ROXO),
                (r["detalhe"], ROXO), (r["palavras"], AZUL)]
        for j, (v, cor) in enumerate(vals, 1):
            wc.cell(i, j, v).font = Font(name=FONTE, size=10, color=cor)
    ult = len(linhas) + 1
    wc.freeze_panes = "A2"
    wc.auto_filter.ref = f"A1:K{ult}"

    wf = wb.create_sheet("Campos")
    cab(wf, ["Família", "Camada", "Sentido (PT)", "Palavras em inglês aceitas"], [9, 18, 26, 140])
    i = 2
    for camada, dic, chaves in [("principal", CAMPOS, analisadas), ("outra origem", OUTRA_ORIGEM, OUTRA_ORIGEM),
                                ("forma tradicional", CAMPOS_EXTRA, CAMPOS_EXTRA),
                                ("sentido derivado", DERIVADO, DERIVADO)]:
        for f in chaves:
            for j, v in enumerate([f, camada, dic[f][0], dic[f][1]], 1):
                wf.cell(i, j, v).font = Font(name=FONTE, size=10, color=ROXO)
            i += 1

    wr = wb.create_sheet("Resumo", 1)
    cab(wr, ["Família", "Sentido principal", "Caracteres HSK 1–6", "Principal", "+ Outra origem",
             "+ Forma tradicional", "+ Sentido derivado", "% principal", "% + outra origem e tradicional",
             "% com tudo", "Ganho (pontos %)", "Radical semântico (etimologia)", "% semântico"],
        [9, 22, 11, 10, 10, 11, 11, 10, 13, 10, 10, 13, 10])
    rng = lambda col: f"Caracteres!${col}$2:${col}${ult}"  # noqa: E731
    for i, f in enumerate(analisadas, 2):
        wr.cell(i, 1, f).font = Font(name=FONTE, size=10, color=ROXO)
        wr.cell(i, 2, f'=INDEX(Campos!$C:$C,MATCH(A{i},Campos!$A:$A,0))').font = Font(name=FONTE, size=10,
                                                                                    color=VERDE)
        forms = [f"=COUNTIFS({rng('D')},A{i})"]
        forms += [f'=COUNTIFS({rng("D")},A{i},{rng("H")},"{cm}")' for cm in CAMADAS[:4]]
        forms += [f"=D{i}/C{i}", f"=(D{i}+E{i}+F{i})/C{i}", f"=(D{i}+E{i}+F{i}+G{i})/C{i}", f"=(J{i}-H{i})*100",
                  f'=COUNTIFS({rng("D")},A{i},{rng("E")},"semântico")', f"=L{i}/C{i}"]
        for j, fm in enumerate(forms, 3):
            cel = wr.cell(i, j, fm)
            cel.font = Font(name=FONTE, size=10)
            if j in (8, 9, 10, 13):
                cel.number_format = PCT
            if j == 11:
                cel.number_format = "0"
    wr.freeze_panes = "A2"

    PLANILHAS.mkdir(parents=True, exist_ok=True)
    if SAIDA.exists():
        arq = PLANILHAS / "arquivo"
        arq.mkdir(exist_ok=True)
        shutil.copy2(SAIDA, arq / f"{SAIDA.stem}_{datetime.now():%Y-%m-%d_%H%M%S}.xlsx")
    wb.save(SAIDA)
    log.saida(SAIDA)

    # ---------- resultado no log (mesma conta das fórmulas) ----------
    log.linha("")
    log.linha("Família | sentido | N | % principal | % +origem/trad | % tudo | ganho | ganhos (camada: caracteres)")
    res = []
    for f in analisadas:
        rs = [r for r in linhas if r["fam"] == f]
        n = len(rs)
        k = Counter(r["camada"] for r in rs)
        p1 = k["principal"] / n
        p2 = (k["principal"] + k["outra origem"] + k["forma tradicional"]) / n
        p3 = (n - k["nenhuma"]) / n
        ganhos = "; ".join(f"{cm}: " + "".join(r["c"] for r in rs if r["camada"] == cm)
                           for cm in CAMADAS[1:4] if k[cm])
        res.append((p3, f, n, p1, p2, ganhos, "".join(r["c"] for r in rs if r["camada"] == "nenhuma")[:10]))
    for p3, f, n, p1, p2, g, nao in sorted(res, reverse=True):
        log.linha(f"{f} | {CAMPOS[f][0]} | {n} | {p1:.0%} | {p2:.0%} | {p3:.0%} | {(p3 - p1) * 100:+.0f} | "
                  f"{g} | ainda fogem: {nao}")
    log.fechar()


if __name__ == "__main__":
    main()
