/**
 * Convert dotted IPv4 string to an unsigned 32-bit integer.
 * Returns null for malformed input (wrong octet count, non-numeric, or out-of-range octets).
 */
function ipToInt(ipString) {
    const octets = ipString.split('.');
    if (octets.length !== 4) return null;

    let value = 0;
    for (let i = 0; i < 4; i++) {
        const part = parseInt(octets[i], 10);

        // Validate each octet
        if (isNaN(part) || part < 0 || part > 255) return null;
        value = (value << 8) + part;
    }

    // Ensure ip is represented as 32-bit integer
    return value >>> 0;
}

/**
 * Parse a CIDR string (e.g. "10.0.0.0/8") into a base address and mask.
 * Returns { network, mask } on success or null on invalid CIDR.
 */
function parseCIDR(cidrString) {
    const parts = cidrString.trim().split('/');
    const baseIp = parts[0];
    const prefixStr = parts[1];
    const prefix = prefixStr === undefined ? NaN : parseInt(prefixStr, 10);
    const base = ipToInt(baseIp);

    // Validate base and prefix
    if (base === null || isNaN(prefix) || prefix < 0 || prefix > 32) return null;

    // Create subnet mask
    const mask = prefix === 0 ? 0 : (0xffffffff << (32 - prefix)) >>> 0;
    const network = base & mask;
    return { network, mask };
}



// CIDR ranges injected from terraform with templatefile(..., {restrictedCidrs = jsonencode(["127.0.0.0/24"])})
const restrictedCidrs = ${restrictedCidrs};

let parsedCidrs = [];
for (let i = 0; i < restrictedCidrs.length; i++) {
    const parsed = parseCIDR(restrictedCidrs[i]);
    if (parsed !== null) {
        parsedCidrs.push(parsed);
    }
}

const queryParamKey = "ndla_restricted";

function isRestricted(ip) {
    const ipInt = ipToInt(ip);
    if (ipInt === null) return false;

    for (let i = 0; i < parsedCidrs.length; i++) {
        const cidr = parsedCidrs[i];
        const network = cidr.network;
        const mask = cidr.mask;
        if ((ipInt & mask) === network) return true;
    }

    return false;
}

function handler(event) {
    const clientIp = event.viewer.ip;
    const restricted = clientIp && isRestricted(clientIp);
    const request = event.request;

    // Normalize cache key by adding a synthetic query parameter for restricted users.
    request.querystring = request.querystring || {};

    if (restricted) {
        request.querystring[queryParamKey] = { value: "1" };
    } else if (request.querystring[queryParamKey]) {
        // Strip the param for unrestricted traffic so it consistently uses the unrestricted cache key.
        delete request.querystring[queryParamKey];
    }

    return request;
}
