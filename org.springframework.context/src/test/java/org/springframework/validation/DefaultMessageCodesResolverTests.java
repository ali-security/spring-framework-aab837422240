/*
 * Copyright 2002-2010 the original author or authors.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package org.springframework.validation;

import static org.junit.Assert.*;

import org.junit.Test;

/**
 * Unit tests for {@link DefaultMessageCodesResolver}.
 */
public class DefaultMessageCodesResolverTests {

	private DefaultMessageCodesResolver resolver = new DefaultMessageCodesResolver();


	@Test  // gh-37642
	public void shouldResolveIndexedFieldMessageCodeWithMaxNumberOfKeys() throws Exception {
		String[] codes = resolver.resolveMessageCodes("errorCode", "objectName", "a[0][1][2][3][4][5][6][7]", null);
		assertArrayEquals(new String[] {
				"errorCode.objectName.a[0][1][2][3][4][5][6][7]",
				"errorCode.objectName.a[0][1][2][3][4][5][6]",
				"errorCode.objectName.a[0][1][2][3][4][5]",
				"errorCode.objectName.a[0][1][2][3][4]",
				"errorCode.objectName.a[0][1][2][3]",
				"errorCode.objectName.a[0][1][2]",
				"errorCode.objectName.a[0][1]",
				"errorCode.objectName.a[0]",
				"errorCode.objectName.a",
				"errorCode.a[0][1][2][3][4][5][6][7]",
				"errorCode.a[0][1][2][3][4][5][6]",
				"errorCode.a[0][1][2][3][4][5]",
				"errorCode.a[0][1][2][3][4]",
				"errorCode.a[0][1][2][3]",
				"errorCode.a[0][1][2]",
				"errorCode.a[0][1]",
				"errorCode.a[0]",
				"errorCode.a",
				"errorCode" }, codes);
	}

	@Test  // gh-37642
	public void resolveMessageCodesLimitsIndexedVariants() throws Exception {
		String field = "a" + repeat("[0]", 1000);
		String[] codes = resolver.resolveMessageCodes("errorCode", "objectName", field, null);
		assertArrayEquals(new String[] {
				"errorCode.objectName." + field,
				"errorCode." + field,
				"errorCode" }, codes);
	}

	@Test  // gh-37642
	public void resolveMessageCodesLimitsIndexedVariantsForNestedField() throws Exception {
		String field = "a.b" + repeat("[0]", 9);
		String[] codes = resolver.resolveMessageCodes("errorCode", "objectName", field, null);
		assertArrayEquals(new String[] {
				"errorCode.objectName." + field,
				"errorCode." + field,
				"errorCode.b" + repeat("[0]", 9),
				"errorCode" }, codes);
	}


	private static String repeat(String str, int count) {
		StringBuilder sb = new StringBuilder(str.length() * count);
		for (int i = 0; i < count; i++) {
			sb.append(str);
		}
		return sb.toString();
	}

}
