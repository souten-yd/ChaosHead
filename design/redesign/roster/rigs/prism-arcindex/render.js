'use strict';
window.ArcIndexRenderer = class {
    constructor(definitions) {
        this.parts = {};
        this.ready = false;
        this.loaded = Promise.all(Object.entries(definitions).map(async ([name, part]) => {
            const image = new Image();
            image.src = part.src;
            await image.decode();
            if (image.naturalWidth !== part.width || image.naturalHeight !== part.height) {
                throw Error('Invalid Arc Index sprite: ' + name);
            }
            this.parts[name] = {...part, image};
        })).then(() => { this.ready = true; }).catch(() => {});
    }

    part(ctx, name, x, y, angle) {
        const {image, pivot} = this.parts[name];
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(angle);
        ctx.drawImage(image, -pivot[0], -pivot[1]);
        ctx.restore();
    }

    draw(ctx, {x, y, scale = 1, facing = 1, time, dash = 0, charge = 0, scatter = 0, fade = 1}) {
        if (!this.ready) return false;
        ctx.save();
        ctx.translate(x, y);
        ctx.scale(scale * facing, scale);
        ctx.globalAlpha *= fade;
        this.part(ctx, 'crescent', -35 - 21 * scatter + 9 * charge, 0, -0.45 * dash - 0.32 * scatter);
        this.part(ctx, 'core', 0, 0, Math.sin(time / 800) * 0.13);
        this.part(ctx, 'upper', 15 + 29 * scatter, -27 - 24 * scatter + 15 * charge, 0.45 * dash + 0.7 * scatter + 0.36 * charge);
        this.part(ctx, 'lower', 11 + 34 * scatter, 27 + 25 * scatter - 15 * charge, -0.48 * dash - 0.62 * scatter - 0.4 * charge);
        ctx.restore();
        return true;
    }
};
