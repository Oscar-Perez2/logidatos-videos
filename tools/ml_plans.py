"""Planes del estilo caricatura (ml) para cada video de LogiDatos.

Cada video: hero (descripción del animal para el sprite), scenes (s1..s3) y segs (uno por segmento, sin el cierre).
Segmentos: "hero [pop] [flip] [gray|shake|ghost|sparkle] [zoom=x,y,z]", "img sN [pan]", "size [h]", "map".
python3 tools/ml_plans.py  -> escribe videos/ID/ml/plan.json (sin tocar los que ya existen, salvo --force)
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERO_STYLE = ("character, full body side profile view facing right, isolated on a plain flat solid white background. "
              "Bold clean dark outlines, cel shading with soft gradients and glossy highlights, vibrant saturated colors, kid-friendly educational explainer sticker illustration.")
SCENE_STYLE = ("Bold clean dark outlines, cel shading with soft gradients and glossy highlights, vibrant saturated colors, "
               "kid-friendly educational explainer cartoon illustration, main subject large in the upper two thirds of the frame.")

P = {
    "alce-irlandes": dict(
        hero="Irish elk (giant deer) with enormous wide palmate antlers, reddish-brown coat and a darker shaggy mane on the neck",
        scenes={"s1": "A cartoon Irish elk giant deer in a spring forest with small new fuzzy antlers growing on its head, its huge old shed antlers lying on the grass beside it",
                "s2": "A cartoon Irish elk giant deer with huge palmate antlers happily grazing grass and leafy shoots in a sunny meadow",
                "s3": "A lonely cartoon Irish elk giant deer with huge palmate antlers walking through a snowy Siberian pine forest at dusk, soft falling snow"},
        segs=["hero pop sparkle", "hero zoom=0.72,0.15,1.5", "size h", "img s1", "map", "img s2", "img s3"]),
    "tiburon-ballena": dict(
        hero="whale shark, huge gray-blue shark with white spots and pale stripes, very wide flat mouth, swimming",
        scenes={"s1": "A cartoon whale shark swimming with its enormous mouth wide open, filtering clouds of tiny glowing plankton and small fish in blue water",
                "s2": "A smiling cartoon scuba diver swimming calmly beside a gentle giant whale shark with white spots in clear blue tropical water"},
        segs=["hero pop sparkle", "size", "hero zoom=0.5,0.45,1.7", "img s1", "hero zoom=0.9,0.55,2.0", "img s2", "map"]),
    "anquilosaurio": dict(
        hero="ankylosaurus dinosaur with a low wide body covered in bony armor plates and spikes, a heavy bony club at the tip of its tail, olive-brown",
        scenes={"s1": "A cartoon ankylosaurus swinging its heavy bony tail club with a big impact burst, a startled tyrannosaurus jumping back in surprise, prehistoric forest",
                "s2": "A cartoon ankylosaurus happily munching low ferns and leafy plants in a prehistoric forest",
                "s3": "A cartoon ankylosaurus looking up at a giant fiery meteor streaking across a dramatic orange prehistoric sky"},
        segs=["hero pop sparkle", "size", "hero zoom=0.5,0.35,1.6", "img s1", "hero zoom=0.88,0.5,2.2", "img s2", "img s3"]),
    "triceratops": dict(
        hero="triceratops dinosaur with three horns and a large bony neck frill, green and brown",
        scenes={"s1": "Close-up of a cartoon triceratops chewing green plants with its parrot-like beak, leaves in its mouth, prehistoric meadow",
                "s2": "A cartoon triceratops facing off against a roaring tyrannosaurus rex, dramatic prehistoric standoff",
                "s3": "A cartoon triceratops looking up at a giant fiery meteor streaking across a dramatic orange prehistoric sky"},
        segs=["hero pop sparkle", "size", "hero zoom=0.82,0.42,1.7", "hero zoom=0.9,0.3,2.3", "img s1", "img s2", "img s3"]),
    "rinoceronte-lanudo": dict(
        hero="woolly rhinoceros with thick shaggy brown fur, a small hump and two horns, the front horn long and flattened",
        scenes={"s1": "A cartoon woolly rhinoceros sweeping snow aside with its long flat horn to uncover green grass, snowy Ice Age tundra",
                "s2": "A prehistoric cave wall painting of woolly rhinoceroses in red ochre and charcoal, lit by a flickering torch, a cartoon caveman artist painting it"},
        segs=["hero pop sparkle", "size", "hero zoom=0.9,0.45,2.0", "img s1", "hero zoom=0.45,0.35,1.5", "img s2", "hero gray"]),
    "pangolin": dict(
        hero="pangolin covered in overlapping brown keratin scales, long scaly tail, small head with a long narrow snout",
        scenes={"s1": "A cartoon pangolin rolled up into a tight round scaly ball while a curious lion cub sniffs it, savanna",
                "s2": "A cartoon pangolin sticking its very long thin sticky tongue into a big anthill, ants and termites everywhere",
                "s3": "A sad cartoon pangolin hiding behind a red warning sign in a dark savanna at dusk"},
        segs=["hero pop sparkle", "hero zoom=0.5,0.4,1.6", "img s1", "hero zoom=0.92,0.65,2.2", "img s2", "map", "img s3"]),
    "tilacino": dict(
        hero="thylacine (Tasmanian tiger), slender dog-like marsupial with sandy brown fur, dark stripes across its lower back and a thick stiff tail",
        scenes={"s1": "A cartoon thylacine Tasmanian tiger standing next to a kangaroo like friendly relatives in the Australian bush",
                "s2": "A cartoon mother thylacine Tasmanian tiger with two cute pups peeking out of the pouch on her belly",
                "s3": "A cartoon thylacine Tasmanian tiger prowling through a moonlit Tasmanian forest at night with glowing eyes"},
        segs=["hero pop sparkle", "img s1", "img s2", "hero shake zoom=0.9,0.4,1.8", "hero zoom=0.08,0.55,1.7", "img s3", "hero gray"]),
    "kiwi": dict(
        hero="kiwi bird with a round fluffy brown body covered in hair-like feathers, a long thin slightly curved beak, no visible wings and sturdy legs",
        scenes={"s1": "A cartoon mother kiwi bird standing proudly next to a giant egg almost as big as herself in a nest of leaves",
                "s2": "A cartoon kiwi bird poking its long beak into the soil sniffing out a wiggly earthworm on the forest floor at night",
                "s3": "A cartoon kiwi bird walking under a starry night sky with a big full moon in a New Zealand forest"},
        segs=["hero pop sparkle", "hero zoom=0.45,0.5,1.6", "img s1", "hero zoom=0.97,0.62,2.4", "img s2", "hero zoom=0.4,0.4,1.9", "img s3"]),
    "paraceratherium": dict(
        hero="Paraceratherium, a giant hornless rhinoceros relative with very long legs, a long neck and wrinkled gray skin",
        scenes={"s1": "A gigantic cartoon paraceratherium standing next to a tiny modern rhinoceros for comparison, savanna",
                "s2": "A cartoon paraceratherium stretching its long neck to eat leaves from the top of a tall tree, like a giraffe",
                "s3": "A cartoon paraceratherium standing in a dry dusty landscape with dead trees under a hot sun"},
        segs=["hero pop sparkle", "size h", "img s1", "hero zoom=0.88,0.15,2.0", "img s2", "map", "img s3"]),
    "hipopotamo": dict(
        hero="hippopotamus with a big round gray-purple body, pink cheeks, small ears and short legs",
        scenes={"s1": "A cartoon hippopotamus yawning with its enormous mouth wide open showing two giant tusks, African river",
                "s2": "A cartoon hippopotamus with shiny reddish sweat droplets on its skin under a blazing sun, a cartoon sun with sunglasses in the sky",
                "s3": "A cartoon hippopotamus walking along the bottom of a river underwater, bubbles and small fish around it"},
        segs=["hero pop sparkle", "size", "hero zoom=0.9,0.55,2.0", "img s1", "img s2", "img s3", "hero flip sparkle"]),
    "oso-hormiguero": dict(
        hero="giant anteater with a very long tubular snout, a huge bushy tail and gray-brown fur with a black and white diagonal stripe on its shoulder",
        scenes={"s1": "A cartoon giant anteater flicking its extremely long sticky tongue out with motion lines, ants flying",
                "s2": "A cartoon giant anteater tearing open a tall termite mound with its big claws, termites everywhere",
                "s3": "A cartoon giant anteater sleeping curled up under its huge bushy tail like a blanket at night"},
        segs=["hero pop sparkle", "img s1", "img s2", "hero zoom=0.96,0.55,2.2", "hero zoom=0.7,0.9,2.0", "img s3", "map"]),
    "castor-gigante": dict(
        hero="giant prehistoric beaver as big as a bear, dark brown fur, big orange front teeth and a narrow flat tail",
        scenes={"s1": "A cartoon giant beaver swimming in a misty swamp lake with reeds and cattails",
                "s2": "A cartoon giant beaver munching water plants and lily pads at the edge of a lake"},
        segs=["hero pop sparkle", "size", "hero zoom=0.92,0.5,2.2", "hero zoom=0.08,0.75,1.8", "img s1", "img s2", "hero gray"]),
    "casuario": dict(
        hero="southern cassowary, a large flightless bird with shaggy black feathers, a bright blue neck, red wattles, a tall brown helmet-like casque and thick legs with big claws",
        scenes={"s1": "A cartoon cassowary running very fast through the rainforest with speed lines and flying leaves",
                "s2": "A cartoon cassowary eating bright colorful fallen fruits on the rainforest floor, little seedlings sprouting",
                "s3": "A cartoon father cassowary walking proudly with three fluffy striped chicks following him"},
        segs=["hero pop sparkle", "size h", "hero zoom=0.6,0.94,2.4", "hero zoom=0.75,0.1,2.2", "img s1", "img s2", "img s3"]),
    "pez-luna": dict(
        hero="ocean sunfish (Mola mola), a huge flat round silver-gray fish with a tall dorsal fin and a tall anal fin and no real tail, small round mouth, swimming",
        scenes={"s1": "A cartoon ocean sunfish surrounded by a huge cloud of millions of tiny eggs drifting in blue water",
                "s2": "A cartoon ocean sunfish floating flat on its side at the sea surface under a bright sun, a seagull standing on it",
                "s3": "A cartoon ocean sunfish eating glowing jellyfish in the deep blue sea"},
        segs=["hero pop sparkle", "size h", "hero zoom=0.08,0.5,1.8", "img s1", "img s2", "img s3", "hero sparkle"]),
    "oso-cavernas": dict(
        hero="cave bear, a huge bulky brown bear with a domed forehead and thick fur",
        scenes={"s1": "Inside a dark cave full of old cave bear skulls and bones, a cartoon paleontologist with a flashlight looking amazed",
                "s2": "A cartoon cave bear sleeping curled up inside a cozy cave in winter, snow falling outside the entrance, floating Zzz",
                "s3": "A cartoon cave bear happily munching green plants and berries in a meadow"},
        segs=["hero pop sparkle", "size", "img s1", "img s2", "img s3", "hero shake", "hero gray"]),
    "dimetrodon": dict(
        hero="dimetrodon, a sprawling four-legged prehistoric synapsid with a tall red-orange sail on its back and a big head with sharp teeth",
        scenes={"s1": "A cartoon dimetrodon in a primitive Permian landscape with strange early plants and a smoking volcano in the distance"},
        segs=["hero pop sparkle", "size", "img s1", "hero zoom=0.5,0.2,1.6", "hero flip sparkle", "hero shake zoom=0.9,0.6,2.2", "hero gray"]),
    "gran-alca": dict(
        hero="great auk, a large flightless black-and-white seabird like a penguin, standing upright, with a heavy grooved black beak and a white spot in front of each eye",
        scenes={"s1": "A cartoon great auk swimming fast underwater chasing a silver fish, bubbles trailing behind",
                "s2": "A cartoon great auk standing next to a penguin on an icy coast, both looking at each other surprised",
                "s3": "Sad cartoon great auks on a rocky North Atlantic coast while an old wooden sailing ship approaches in the distance"},
        segs=["hero pop sparkle", "size h", "img s1", "img s2", "map", "img s3", "hero gray"]),
    "diprotodon": dict(
        hero="diprotodon, a giant wombat-like marsupial as big as a hippo, brown fur and a big head",
        scenes={"s1": "A gigantic cartoon diprotodon next to a small wombat and a koala like a family portrait in the Australian bush",
                "s2": "A cartoon mother diprotodon with a cute baby peeking out of the pouch on her belly",
                "s3": "A cartoon diprotodon munching bushes in the dry red Australian outback"},
        segs=["hero pop sparkle", "size", "img s1", "img s2", "img s3", "map", "hero gray"]),
    "ictiosaurio": dict(
        hero="ichthyosaur, a dolphin-shaped prehistoric marine reptile with a long toothy snout, very large eyes, flippers and a fish-like tail fin, blue-gray, swimming",
        scenes={"s1": "A cartoon ichthyosaur swimming side by side with a dolphin in the ocean, showing their similar shapes",
                "s2": "A cartoon mother ichthyosaur swimming with a cute baby ichthyosaur beside her underwater",
                "s3": "A cartoon ichthyosaur chasing a squid and small fish underwater"},
        segs=["hero pop sparkle", "img s1", "hero zoom=0.78,0.45,2.4", "img s2", "img s3", "hero flip", "hero gray"]),
    "deinotherium": dict(
        hero="deinotherium, a huge elephant relative with a short trunk and two tusks that curve downward and backward from its lower jaw, gray skin",
        scenes={"s1": "A cartoon deinotherium using its downward curved tusks to strip bark and branches from a tree"},
        segs=["hero pop sparkle", "size h", "hero zoom=0.88,0.5,2.0", "img s1", "hero zoom=0.95,0.55,2.3", "map", "hero gray"]),
    "tapir": dict(
        hero="Brazilian tapir, a dark brown pig-like body with a short flexible trunk-like snout and small ears with white tips",
        scenes={"s1": "A cartoon tapir standing between a horse and a rhinoceros like a family portrait in a meadow",
                "s2": "A cute cartoon baby tapir with white stripes and spots like a watermelon, sitting next to a watermelon slice",
                "s3": "A cartoon tapir swimming happily in a jungle river"},
        segs=["hero pop sparkle", "hero zoom=0.95,0.45,2.2", "img s1", "img s2", "hero flip sparkle", "img s3", "map"]),
    "equidna": dict(
        hero="short-beaked echidna, a small round body covered in cream and black spines with a long thin snout",
        scenes={"s1": "A cartoon echidna standing next to a platypus, each with an egg in front of them, on a riverbank",
                "s2": "A cartoon echidna sniffing the ground with its long snout, glowing electric signal waves detecting a worm underground",
                "s3": "A cute tiny pink baby echidna (puggle) curled up next to its mother echidna"},
        segs=["hero pop sparkle", "hero zoom=0.45,0.35,1.6", "hero zoom=0.95,0.65,2.4", "img s1", "img s2", "img s3", "hero sparkle"]),
    "entelodonte": dict(
        hero="entelodont (hell pig), a large pig-like prehistoric beast with a huge long skull, bony knobs on its cheeks, humped shoulders and dark brown bristly fur",
        scenes={"s1": "A cartoon entelodont standing between a hippopotamus and a whale peeking out of the water like a family portrait",
                "s2": "A cartoon entelodont sniffing around and eating roots, fruits and an old bone on the ground"},
        segs=["hero pop sparkle", "size h", "hero zoom=0.85,0.5,1.8", "img s1", "img s2", "hero shake zoom=0.82,0.6,2.0", "map"]),
    "cuaga": dict(
        hero="quagga, a zebra with stripes only on its head and neck, the rest of the body plain chestnut brown, with white legs",
        scenes={"s1": "A cartoon quagga grazing grass on the golden South African plains",
                "s2": "A cartoon quagga standing next to a plains zebra with a glowing DNA double helix floating between them",
                "s3": "A sad lonely cartoon quagga on an empty grassland at sunset, old wooden wagons on the horizon"},
        segs=["hero pop sparkle", "hero zoom=0.75,0.3,1.6", "map", "img s1", "img s2", "img s3", "hero gray"]),
    "dunkleosteus": dict(
        hero="dunkleosteus, a huge prehistoric armored fish with a heavy bony plated head and sharp blade-like jaws, dark gray, swimming",
        scenes={"s1": "Close-up of a cartoon dunkleosteus with its bony blade-like jaws wide open, little sparks on the sharp plates",
                "s2": "A cartoon dunkleosteus chasing smaller prehistoric fish in an ancient Devonian sea"},
        segs=["hero pop sparkle", "hero zoom=0.85,0.45,1.8", "img s1", "hero shake zoom=0.95,0.6,1.6", "size", "img s2", "hero gray"]),
    "macrauchenia": dict(
        hero="macrauchenia, a long-necked South American prehistoric mammal like a mix of camel, horse and tapir, with a short trunk and tan fur",
        scenes={"s1": "A cartoon macrauchenia standing in a funny lineup next to a camel, a horse and a tapir",
                "s2": "A young cartoon naturalist explorer with a notebook digging up a big fossil skeleton on a beach, an old sailing ship in the background"},
        segs=["hero pop sparkle", "img s1", "hero zoom=0.9,0.15,2.2", "img s2", "hero flip sparkle", "hero sparkle", "hero gray"]),
    "uro": dict(
        hero="aurochs, a huge wild black bull with long forward-curving horns and a pale stripe along its back",
        scenes={"s1": "A cartoon aurochs bull standing next to a cartoon dairy cow, ancestor and descendant, farm meadow",
                "s2": "A cartoon Roman general in a red cape writing on a scroll, amazed at a gigantic aurochs bull"},
        segs=["hero pop sparkle", "size h", "hero zoom=0.88,0.25,2.0", "img s1", "map", "img s2", "hero gray"]),
    "arsinoiterio": dict(
        hero="arsinoitherium, a rhino-like prehistoric mammal with two enormous hollow horns side by side on its nose, gray-brown",
        scenes={"s1": "A cartoon arsinoitherium standing next to an elephant like a family portrait",
                "s2": "A cartoon arsinoitherium munching tough leafy plants in a swampy jungle"},
        segs=["hero pop sparkle", "hero zoom=0.9,0.3,2.0", "size", "img s1", "img s2", "map", "hero gray"]),
    "megalania": dict(
        hero="megalania, a gigantic monitor lizard like a huge Komodo dragon, scaly olive-brown with spots and a forked tongue",
        scenes={"s1": "A gigantic cartoon megalania lizard next to a much smaller Komodo dragon for comparison",
                "s2": "A cartoon megalania hiding in the Australian outback at sunset while early human hunters appear on the horizon"},
        segs=["hero pop sparkle", "size", "img s1", "hero zoom=0.92,0.55,2.0", "hero shake", "hero zoom=0.08,0.6,1.6", "img s2"]),
    "velociraptor": dict(
        hero="velociraptor as modern science shows it, a turkey-sized feathered dinosaur with brown and white feathers, a long tail and a big curved sickle claw on each foot",
        scenes={"s1": "A cartoon feathered velociraptor leaping to catch a small lizard in the desert"},
        segs=["hero pop sparkle", "size", "hero zoom=0.45,0.4,1.6", "hero zoom=0.6,0.94,2.4", "img s1", "map", "hero gray"]),
    "parasaurolophus": dict(
        hero="parasaurolophus, a duck-billed dinosaur with a long backward-curving tube-shaped crest on its head, green with stripes",
        scenes={"s1": "A cartoon parasaurolophus eating plants with its duck bill beside a swamp",
                "s2": "Two cartoon parasaurolophus side by side, one walking on two legs and the other on four legs"},
        segs=["hero pop sparkle", "hero zoom=0.82,0.12,2.0", "hero shake", "size", "img s1", "img s2", "map"]),
    "vaca-marina-steller": dict(
        hero="Steller's sea cow, a gigantic manatee-like sea mammal with a small head, rough bark-like dark skin and a whale-like tail, swimming",
        scenes={"s1": "A cartoon Steller's sea cow munching kelp seaweed in cold shallow water",
                "s2": "A cartoon 18th century naturalist with a notebook on a rocky northern island shore, a huge sea cow in the water"},
        segs=["hero pop sparkle", "size", "hero zoom=0.9,0.5,2.2", "img s1", "hero zoom=0.5,0.45,1.8", "img s2", "hero gray"]),
    "moa": dict(
        hero="giant moa, an enormous flightless bird with a long neck, shaggy brown feathers, no wings and thick legs",
        scenes={"s1": "A cartoon giant moa reaching up to eat leaves and fruits from a tree in a New Zealand forest",
                "s2": "A giant cartoon Haast's eagle swooping down toward a giant moa"},
        segs=["hero pop sparkle", "size h", "hero flip", "hero zoom=0.5,0.45,1.6", "img s1", "img s2", "hero gray"]),
    "andrewsarchus": dict(
        hero="andrewsarchus, a large prehistoric mammal with a huge long wolf-like skull and big teeth, shaggy dark fur and hoofed feet",
        scenes={"s1": "A huge fossil skull of andrewsarchus displayed in a museum with a measuring tape beside it",
                "s2": "A cartoon andrewsarchus rooting for food like a giant wild boar, eating fruits and roots",
                "s3": "A cartoon andrewsarchus standing on a beach next to a hippopotamus, a whale tail splashing in the sea"},
        segs=["hero pop sparkle", "img s1", "hero shake", "img s2", "map", "img s3", "hero ghost"]),
    "tiranosaurio": dict(
        hero="Tyrannosaurus rex, a huge green-brown dinosaur with a massive head, sharp teeth, tiny arms and a long tail, standing on two legs",
        scenes={"s1": "A cartoon tyrannosaurus rex roaring with its mouth wide open showing huge teeth, dramatic jungle",
                "s2": "A cartoon tyrannosaurus rex looking up at a giant fiery meteor streaking across a dramatic orange sky"},
        segs=["hero pop sparkle", "size", "hero zoom=0.85,0.22,2.2", "img s1", "hero zoom=0.68,0.42,2.2", "hero zoom=0.08,0.45,1.6", "img s2"]),
    "espinosaurio": dict(
        hero="spinosaurus, a very long dinosaur with a tall sail on its back, a long narrow crocodile-like snout and a tall paddle-like tail",
        scenes={"s1": "A cartoon spinosaurus wading in a river catching a big fish with its crocodile-like jaws",
                "s2": "A cartoon spinosaurus swimming underwater using its tall paddle-like tail"},
        segs=["hero pop sparkle", "size", "hero zoom=0.5,0.15,1.7", "hero zoom=0.9,0.35,2.2", "img s1", "img s2", "map"]),
}


def parse_seg(s, maps, vid):
    t = s.split()
    v = t[0]
    d = {"v": v}
    if v == "img":
        d["img"] = t[1]
        if len(t) > 2:
            d["pan"] = t[2]
    elif v == "size":
        if "h" in t[1:]:
            d["dim"] = "h"
    elif v == "map":
        d.update(maps[vid])
        if "pins" in d:
            d["pins"] = [list(p) for p in d["pins"]]
        if isinstance(d.get("view"), (list, tuple)):
            d["view"] = list(d["view"])
    elif v == "hero":
        for x in t[1:]:
            if x == "pop":
                d["pop"] = True
            elif x == "flip":
                d["flip"] = True
            elif x in ("gray", "shake", "ghost", "sparkle"):
                d["fx"] = x
            elif x.startswith("zoom="):
                d["zoom"] = [float(y) for y in x[5:].split(",")]
    return d


def main():
    maps = json.load(open(os.path.join(ROOT, "tools", "ml_maps.json")))
    force = "--force" in sys.argv
    for vid, p in P.items():
        spec = json.load(open(os.path.join(ROOT, "videos", vid, "spec.json"), encoding="utf-8"))
        assert len(p["segs"]) == len(spec["segments"]) - 1, vid
        d = os.path.join(ROOT, "videos", vid, "ml")
        os.makedirs(d, exist_ok=True)
        f = os.path.join(d, "plan.json")
        if os.path.exists(f) and not force:
            continue
        env = spec["env"]
        plan = {"env": env, "segs": [parse_seg(s, maps, vid) for s in p["segs"]] + [{"v": "logo"}]}
        for s in plan["segs"]:
            if s["v"] == "img":
                assert s["img"] in p["scenes"], (vid, s)
        json.dump(plan, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("ok", len(P))


if __name__ == "__main__":
    main()
