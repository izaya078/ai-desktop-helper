import queue
import threading
from PIL import Image, ImageDraw, ImageGrab, ImageTk
from core.config_store import CONFIG
from ui.character import make_helper_frame

class SpriteMixin:
    """Sprite behavior for the taskbar companion."""

    def _invalidate_sprite_cache(self):
        self._sprite_frame_generation += 1
        self._photo_cache.clear()
        self._last_photo = None

    def get_photo(self, step: int, gesture: str):
        preset = CONFIG.data.get("character", "classic")
        show_drone = bool(CONFIG.data.get("drone_enabled", False))
        fast_anims = ("walk", "juggle", "talk", "drag", "dance", "workout", "boxing", "music", "magic", "sit")
        phase = step if (gesture in fast_anims or show_drone) else (step // 2)
        phase %= 36
        cache_key = (gesture, self.direction, preset, show_drone)
        frames = self._photo_cache.get(cache_key)
        if frames is not None:
            self._photo_cache.move_to_end(cache_key)
            photo = frames.get(phase)
            if photo is not None:
                self._last_photo = photo
                return photo
        else:
            self._photo_cache[cache_key] = {}
            self._photo_cache.move_to_end(cache_key)
            while len(self._photo_cache) > 4:
                self._photo_cache.popitem(last=False)

        if cache_key not in self._sprite_frame_building:
            self._sprite_frame_building.add(cache_key)
            generation = self._sprite_frame_generation
            self.root.after_idle(self._start_sprite_frame_build, cache_key, generation)
        self._schedule_sprite_frame_loader()
        return self._last_photo

    def _start_sprite_frame_build(self, cache_key, generation):
        if generation != self._sprite_frame_generation:
            self._sprite_frame_building.discard(cache_key)
            return
        threading.Thread(
            target=self._build_sprite_frames,
            args=(cache_key, generation),
            name="Sprite-Frame-Preloader",
            daemon=True,
        ).start()

    def _build_sprite_frames(self, cache_key, generation):
        gesture, direction, preset, show_drone = cache_key
        fast_anims = (
            "walk", "juggle", "talk", "drag", "dance", "workout",
            "boxing", "music", "magic", "sit",
        )
        step_multiplier = 1 if gesture in fast_anims or show_drone else 2
        error = None
        try:
            for phase in range(36):
                if generation != self._sprite_frame_generation:
                    break
                img = make_helper_frame(
                    phase * step_multiplier,
                    gesture=gesture,
                    preset_key=preset,
                    show_drone=show_drone,
                )
                if direction == -1:
                    img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                self._sprite_frame_queue.put(("frame", generation, cache_key, phase, img))
        except Exception as exc:
            error = exc
        finally:
            self._sprite_frame_queue.put(("done", generation, cache_key, None, error))

    def _schedule_sprite_frame_loader(self):
        if self._sprite_frame_loader_pending:
            return
        self._sprite_frame_loader_pending = True
        self.root.after(4, self._load_sprite_frames)

    def _load_sprite_frames(self):
        self._sprite_frame_loader_pending = False
        processed = 0
        while processed < 2:
            try:
                kind, generation, cache_key, phase, payload = self._sprite_frame_queue.get_nowait()
            except queue.Empty:
                break

            if kind == "done":
                self._sprite_frame_building.discard(cache_key)
                if payload is not None:
                    print(f"[Підготовка кадрів] {payload}")
            elif generation == self._sprite_frame_generation:
                frames = self._photo_cache.setdefault(cache_key, {})
                self._photo_cache.move_to_end(cache_key)
                frames[phase] = ImageTk.PhotoImage(master=self.root, image=payload)
                while len(self._photo_cache) > 4:
                    self._photo_cache.popitem(last=False)
                processed += 1

        if self._sprite_frame_building:
            self._schedule_sprite_frame_loader()
