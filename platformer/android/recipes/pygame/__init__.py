from os.path import join

from pythonforandroid.recipe import CompiledComponentsPythonRecipe
from pythonforandroid.toolchain import current_directory


class Pygame2Recipe(CompiledComponentsPythonRecipe):
    """
    python-for-android's own pygame recipe (v2024.01.21), pinned to pygame 2.6.1.

    Recipe to build apps based on SDL2-based pygame.

    .. warning:: Some pygame functionality is still untested, and some
        dependencies like freetype, postmidi and libjpeg are currently
        not part of the build. It's usable, but not complete.
    """

    # The same pygame as the desktop game (requirements.txt). The PyPI source
    # archive ships the Cython-generated C files (pygame._sdl2.video, used by
    # core/display.py), which the GitHub archive lacks.
    version = '2.6.1'
    url = 'https://files.pythonhosted.org/packages/source/p/pygame/pygame-{version}.tar.gz'

    site_packages_name = 'pygame'
    name = 'pygame'

    depends = ['sdl2', 'sdl2_image', 'sdl2_mixer', 'sdl2_ttf', 'setuptools', 'jpeg', 'png']
    call_hostpython_via_targetpython = False  # Due to setuptools
    install_in_hostpython = False

    def prebuild_arch(self, arch):
        super().prebuild_arch(arch)
        with current_directory(self.get_build_dir(arch.arch)):
            setup_template = open(join("buildconfig", "Setup.Android.SDL2.in")).read()
            # pygame 2.6's Android template forgets the SIMD blitters that
            # alphablit.c calls (SSE2 on x86, NEON through sse2neon on ARM):
            # without them pygame.surface fails to load ("cannot locate symbol
            # alphablit_alpha_sse2_argb_surf_alpha"). Same sources as desktop.
            plain_surface = "surface src_c/surface.c"
            assert plain_surface in setup_template, "pygame's Android Setup template changed"
            setup_template = setup_template.replace(
                plain_surface,
                "surface src_c/simd_blitters_sse2.c src_c/simd_blitters_avx2.c src_c/surface.c",
            )
            # pygame's modules call the C maths library (pow, sqrt, ...) without linking
            # it. Android 6 and later find it anyway; Android 5 does not, and the game
            # stops on its first import ("cannot locate symbol pow referenced by
            # pygame/color.so"). Every module links $(SDL), so link libm there.
            sdl_lines = [line for line in setup_template.splitlines() if line.startswith("SDL =")]
            assert len(sdl_lines) == 1, "pygame's Android Setup template changed"
            setup_template = setup_template.replace(sdl_lines[0], sdl_lines[0] + " -lm")
            env = self.get_recipe_env(arch)
            env['ANDROID_ROOT'] = join(self.ctx.ndk.sysroot, 'usr')

            png = self.get_recipe('png', self.ctx)
            png_lib_dir = join(png.get_build_dir(arch.arch), '.libs')
            png_inc_dir = png.get_build_dir(arch)

            jpeg = self.get_recipe('jpeg', self.ctx)
            jpeg_inc_dir = jpeg_lib_dir = jpeg.get_build_dir(arch.arch)

            sdl_mixer_includes = ""
            sdl2_mixer_recipe = self.get_recipe('sdl2_mixer', self.ctx)
            for include_dir in sdl2_mixer_recipe.get_include_dirs(arch):
                sdl_mixer_includes += f"-I{include_dir} "

            sdl2_image_includes = ""
            sdl2_image_recipe = self.get_recipe('sdl2_image', self.ctx)
            for include_dir in sdl2_image_recipe.get_include_dirs(arch):
                sdl2_image_includes += f"-I{include_dir} "

            setup_file = setup_template.format(
                sdl_includes=(
                    " -I" + join(self.ctx.bootstrap.build_dir, 'jni', 'SDL', 'include') +
                    " -L" + join(self.ctx.bootstrap.build_dir, "libs", str(arch)) +
                    " -L" + png_lib_dir + " -L" + jpeg_lib_dir + " -L" + arch.ndk_lib_dir_versioned),
                sdl_ttf_includes="-I"+join(self.ctx.bootstrap.build_dir, 'jni', 'SDL2_ttf'),
                sdl_image_includes=sdl2_image_includes,
                sdl_mixer_includes=sdl_mixer_includes,
                jpeg_includes="-I"+jpeg_inc_dir,
                png_includes="-I"+png_inc_dir,
                freetype_includes=""
            )
            open("Setup", "w").write(setup_file)

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        env['USE_SDL2'] = '1'
        env["PYGAME_CROSS_COMPILE"] = "TRUE"
        env["PYGAME_ANDROID"] = "TRUE"
        return env


recipe = Pygame2Recipe()
