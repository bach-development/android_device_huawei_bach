/*
 * Copyright (C) 2026 The Android Open Source Project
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

#include <cstdlib>
#include <cstring>

#include <utils/String8.h>
#include <utils/String16.h>

extern "C" char16_t* strdup8to16(const char* source, size_t* out_length) {
    if (source == nullptr) return nullptr;

    const android::String16 converted(source);
    const size_t size = (converted.size() + 1) * sizeof(char16_t);
    auto* result = static_cast<char16_t*>(malloc(size));
    if (result == nullptr) return nullptr;

    memcpy(result, converted.string(), size);
    if (out_length != nullptr) *out_length = converted.size();
    return result;
}

extern "C" char* strndup16to8(const char16_t* source, size_t length) {
    if (source == nullptr) return nullptr;

    const android::String8 converted(source, length);
    const size_t size = converted.size() + 1;
    auto* result = static_cast<char*>(malloc(size));
    if (result == nullptr) return nullptr;

    memcpy(result, converted.c_str(), size);
    return result;
}
