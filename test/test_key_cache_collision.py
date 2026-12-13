# SPDX-License-Identifier: (Apache-2.0 OR MIT)
# Copyright ijl (2026)

import orjson

# "admin" and "group:tkim2bobgfja6gmln7n" are distinct strings that share the
# XXH3-64 digest 0x19b19e5427af313f. Keys of 64 bytes or fewer are interned in
# a process-wide cache indexed by that digest, so parsing either key used to
# make the other resolve to it for the lifetime of the process.
COLLIDING_A = "admin"
COLLIDING_B = "group:tkim2bobgfja6gmln7n"

DOC_A = b'{"admin":false}'
DOC_B = b'{"group:tkim2bobgfja6gmln7n":true}'


class TestKeyCacheCollision:
    def test_colliding_keys_across_documents(self):
        """
        A key interned by one document is not substituted for a colliding key
        in a later document, in either order.
        """
        assert orjson.loads(DOC_B) == {COLLIDING_B: True}
        assert orjson.loads(DOC_A) == {COLLIDING_A: False}
        assert orjson.loads(DOC_B) == {COLLIDING_B: True}

    def test_colliding_keys_in_one_document(self):
        """
        Both keys survive within a single object.
        """
        obj = orjson.loads(b'{"admin":false,"group:tkim2bobgfja6gmln7n":true}')
        assert obj == {COLLIDING_A: False, COLLIDING_B: True}
        assert len(obj) == 2

    def test_colliding_keys_repeated(self):
        """
        Interleaving the two keys does not degrade into one of them.
        """
        for _ in range(16):
            assert orjson.loads(DOC_A) == {COLLIDING_A: False}
            assert orjson.loads(DOC_B) == {COLLIDING_B: True}

    def test_colliding_keys_nested(self):
        """
        The substitution does not occur for keys nested in the same document.
        """
        obj = orjson.loads(b'{"a":{"admin":1},"b":{"group:tkim2bobgfja6gmln7n":2}}')
        assert obj == {"a": {COLLIDING_A: 1}, "b": {COLLIDING_B: 2}}

    def test_non_colliding_keys_unaffected(self):
        """
        Ordinary keys still parse correctly through the cache.
        """
        obj = {f"key_{idx}": idx for idx in range(2048)}
        assert orjson.loads(orjson.dumps(obj)) == obj
