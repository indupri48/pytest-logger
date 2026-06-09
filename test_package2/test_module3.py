def test_pass(logger):
    
    logger.info("test_pass1 log")

    assert False, "asserted false"

def test_pass2(logger):
    
    logger.info("test_pass2 log")

    raise AssertionError("Hello")