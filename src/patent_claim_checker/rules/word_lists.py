"""Word lists used by the antecedent basis check. Additions are welcome, with a test."""

# Words that end a phrase.
BOUNDARY = frozenset(
    """
    a an one two three four five six each every any all both some more most least no not
    another other others such same this that these those it its they their them which who whose
    and or but nor if when where whereby wherein while then than so as at by for from in into
    of off on onto out over per through to toward towards under until up upon via with within
    without about above across adjacent after against along among around before behind below
    beneath beside between beyond during near opposite outside inside
    is are was were be been being has have had do does can could may might must shall should
    will would
    claim claims preceding previous foregoing according
    comprise comprises consist consists include includes contain contains
    accommodates acts allows applies causes closes collects communicates compares connects
    controls converts corresponds covers defines delivers detects determines drives drops emits
    enables encloses engages enters exceeds extends faces falls feeds flows forms generates heats
    holds houses increases indicates joins leaves lies limits measures meets moves opens
    operates passes prevents produces projects protrudes provides reacts receives reduces
    regulates releases remains removes responds retains rises rotates seals selects sends separates
    slides stores supplies supports surrounds transfers transmits turns
    open close move rotate slide flow pass receive provide supply prevent reduce increase
    allow cause control detect determine generate produce
    greater less equal suitable operable operatively respectively characterised characterized
    """.split()
) - {"control", "flow", "supply", "slide", "increase"}  # more often nouns in claims

# Nouns that end in -ed, -ing, -ly or -able.
NOUNS_LIKE_VERBS = frozenset(
    """
    bed feed reed seed speed thread
    bearing building bushing casing coating coupling fitting housing lining mounting opening
    piping ring setting spring string tubing winding wing wiring
    assembly family supply
    cable table variable
    """.split()
)

# Words that describe a noun but are not one. "the second" alone is never reported.
DESCRIBING = frozenset(
    """
    first second third fourth fifth further additional inner outer upper lower left right
    front rear top bottom main primary secondary central external internal
    """.split()
)

# Terms that can follow "the" without being introduced.
NO_INTRODUCTION = frozenset("art case following former group invention latter one step way".split())

# Features something always has, allowed in the form "the length of ...".
BUILT_IN_FEATURES = frozenset(
    """
    absence amount area axis base basis bottom centre center circumference composition
    concentration density depth diameter direction edge end exterior form height inside interior
    length level mass maximum middle minimum number outside perimeter position presence pressure
    proportion radius rate ratio rest shape side size speed sum surface temperature thickness top
    total type use value velocity volume weight width
    """.split()
)
