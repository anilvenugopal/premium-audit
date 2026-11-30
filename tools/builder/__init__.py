"""Case builder for the premium audit case suite.

A case is described by a specification file, cases/<folder>/spec.json. The builder turns the
specification into the insured's true year, prints every document and system extract from that
truth, applies the defects the specification lists, and writes the answer key: page labels,
the defect register, the expected payload and the expected result.
"""
