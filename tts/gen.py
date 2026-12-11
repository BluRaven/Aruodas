import soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro("/tmp/kok/kokoro.onnx", "/tmp/kok/voices.bin")
S = {
1: "Welcome. This map shows every Vilnius flat for rent on Aruodas, and prices each one against what a comparable flat in the same spot costs. The Value score is the plain market view: one point oh oh is a fair price, one point two five means about twenty five percent cheaper than similar flats. The For you score is the same idea, after your own preferences. The formula is expected rent plus bills, divided by asking rent plus bills.",
2: "These are your preferences. Set your spot on the map, where you live or work, and every distance is measured from there. The free distance and the euros per extra kilometre charge each listing for being far away. With the defaults, a flat five kilometres away costs fifty euros a month in the score. You can also penalise unrenovated Soviet era blocks and ground floor flats, and filter by rent, size and rooms, each as a from to range.",
3: "The map. The shading shows the rent per square metre of the same standard flat, fifty square metres and two rooms, at every spot, so you can see dearer and cheaper corners inside one district. Fainter squares have fewer listings nearby. Each dot is a listing that passes your filters. You choose what the dot colour, size and label show, and zooming in turns dots into price tags. Click any dot for its card.",
4: "Your top ten right now. Each row is a listing, ranked by your For you score. A score of one point two five or more is roughly the top two percent. What moves its price explains why the model expects what it does. Click a heading to sort, or a row to open the listing on Aruodas.",
5: "Does value rise with price? Each bar is the middle value score of all listings in one rent band. Above one point oh oh means flats in that band tend to be cheaper than their features predict. Click a bar to see exactly how it was worked out.",
6: "What each feature is worth. Each bar shows how much one feature moves the rent, with size and location held fixed. The percentage is e to the power of the coefficient, minus one, times one hundred. Effects multiply rather than add, so plus eight percent and minus three percent on a seven hundred euro flat give about seven hundred and thirty three euros.",
7: "The districts table. Adjusted rent per square metre pulls districts with few listings toward the city median, so a district with three flats cannot look extreme by chance. Premium is the district's own effect, after size, age, features and distance.",
8: "Finally, the limits. Only the search result pages are read, so bills, furniture and photos are not known, and bills are estimated at two euros fifty per square metre. As a rule of thumb, a For you score above one point two five is worth a same day message after a quick check. Above about one point three five, look hard for a catch. The tab called where the data comes from explains every formula.",
}
for n, t in S.items():
    a, sr = k.create(t, voice="af_heart", speed=1.0, lang="en-us")
    sf.write(f"/tmp/kok/out/step{n}.wav", a, sr); print(n, round(len(a)/sr,1))
