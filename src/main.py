"""
音乐转MIDI应用程序入口
"""

import sys
import os
import logging
import warnings


def _is_web_api_runtime() -> bool:
    return "--web-api" in sys.argv


_IS_WEB_API_RUNTIME = _is_web_api_runtime()

if __name__ == "__main__":
    # Source runs must be stopped before importing GUI/runtime dependencies when
    # a global or foreign Python environment would leak incompatible packages.
    from src.utils.source_runtime import require_source_runtime_identity

    require_source_runtime_identity()

from src import __version__
from src.utils.runtime_paths import (
    activate_audio_separator_runtime,
    bootstrap_runtime_environment,
    get_logs_dir,
)
from src.utils.warnings_filter import ensure_standard_streams

# The API executable must preserve its configured log level and dependency
# warnings. These desktop-only noise controls used to run before entry-point
# dispatch, which made the backend's info/debug settings ineffective.
if not _IS_WEB_API_RUNTIME:
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
    os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
    os.environ["ABSL_MIN_LOG_LEVEL"] = "2"

# Normalize standard streams before localized CLI or logging output.
ensure_standard_streams()

# 预先注入 bundled ffmpeg/bin 到 PATH，供 librosa/audioread/subprocess 使用
bootstrap_runtime_environment()

if not _IS_WEB_API_RUNTIME:
    warnings.filterwarnings("ignore", category=UserWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    warnings.filterwarnings("ignore", module="tensorflow")
    warnings.filterwarnings("ignore", module="keras")
    warnings.filterwarnings("ignore", module="basic_pitch")

    logging.getLogger("tensorflow").setLevel(logging.ERROR)
    logging.getLogger("keras").setLevel(logging.ERROR)
    logging.getLogger("absl").setLevel(logging.ERROR)
    logging.getLogger().setLevel(logging.ERROR)

from src.utils.logger import setup_logger
from src.utils.warnings_filter import setup_chinese_environment

def _prepare_torch_runtime_before_pyqt() -> None:
    """Load every required desktop native runtime before importing PyQt.

    Keeping the native load order deterministic lets the same long-lived GUI
    process run PyTorch piano backends and later run ONNX separation.
    """
    # 在 PyQt6 之前预加载 torch/torchaudio，尽早暴露原生运行时问题。
    try:
        import torch  # noqa: F401

        # 只预加载 torchaudio 的原生运行时。2.9 起已移除全局 backend
        # setter；项目转写器显式读取流水线生成的 WAV，不依赖可变全局状态。
        import torchaudio  # noqa: F401
    except Exception as e:
        logging.getLogger(__name__).debug("torch 预加载失败（将在需要时重试）: %s", e)

    # audio-separator is a required desktop component, not an optional route.
    # Bind its ONNX Runtime before PyQt/QtMultimedia can load a conflicting
    # native dependency before the Metal models are initialized.
    try:
        activate_audio_separator_runtime()
        import onnxruntime  # noqa: F401
        from audio_separator.separator import Separator  # noqa: F401
    except (ImportError, OSError) as exc:
        raise RuntimeError(
            "Required desktop separation runtime failed before PyQt startup: "
            f"{type(exc).__name__}: {exc}"
        ) from exc


def _emit_self_test_message(message: str) -> None:
    """Write CLI diagnostics when the executable has an attached console."""
    stream = getattr(sys, "stdout", None)
    if stream is not None:
        print(message, file=stream)


def _run_self_test(
    transcriber_cls=None,
    success_message: str = "SELF-TEST OK: YourMT3+ available",
    load_model: bool = True,
) -> int:
    """运行无界面自检，供发布烟测和终端诊断使用。"""
    setup_chinese_environment()
    logger = setup_logger(log_dir=str(get_logs_dir()), level=logging.DEBUG)
    from src.i18n.translator import t

    try:
        if transcriber_cls is None:
            from src.core.yourmt3_transcriber import YourMT3Transcriber as transcriber_cls

        logger.info(t("startup.self_test_starting"))
        if not transcriber_cls.is_available():
            reason_getter = getattr(transcriber_cls, "get_unavailable_reason", None)
            reason = (
                reason_getter() if callable(reason_getter) else t("startup.yourmt3_unavailable")
            )
            logger.error(t("startup.self_test_failed", reason=reason))
            _emit_self_test_message(reason)
            return 1

        transcriber = None
        try:
            from src.models.data_models import Config

            transcriber = transcriber_cls(Config())
            load_model_fn = getattr(transcriber, "_load_model", None)
            if load_model and callable(load_model_fn):
                logger.info(t("startup.self_test_loading_yourmt3_model"))
                load_model_fn()
        finally:
            if transcriber is not None:
                unload_model = getattr(transcriber, "unload_model", None)
                if callable(unload_model):
                    unload_model()

        logger.info(t("startup.self_test_passed"))
        _emit_self_test_message(success_message)
        return 0
    except Exception as e:
        logger.error(t("startup.self_test_exception", error=e), exc_info=True)
        _emit_self_test_message(f"SELF-TEST FAILED: {e}")
        return 1


def _run_gui_runtime_self_test() -> int:
    """Validate the GUI/Qt/ONNX Runtime load order used by separation modes."""
    setup_chinese_environment()
    logger = setup_logger(log_dir=str(get_logs_dir()), level=logging.DEBUG)
    try:
        _prepare_torch_runtime_before_pyqt()
        from PyQt6.QtWidgets import QApplication  # noqa: F401

        import onnxruntime as ort
        from audio_separator.separator import Separator  # noqa: F401
        from src.utils.gpu_utils import (
            ensure_accelerator_runtime_compatibility,
            get_accelerator_type,
            get_device,
        )

        detected = get_accelerator_type()
        if detected != "mps":
            raise RuntimeError(
                "GUI runtime self-test requires Apple Metal (MPS), "
                f"but detected {detected!r}"
            )
        device = get_device(prefer_gpu=True, gpu_index=0)
        if device != "mps":
            raise RuntimeError(f"Expected mps runtime device, got {device}")
        ensure_accelerator_runtime_compatibility(device)
        providers = ort.get_available_providers()
        if "CPUExecutionProvider" not in providers:
            raise RuntimeError(
                "ONNX Runtime did not expose CPUExecutionProvider: " + ", ".join(providers)
            )
        logger.info(
            "GUI runtime self-test passed: accelerator=mps device=%s providers=%s",
            device,
            providers,
        )
        _emit_self_test_message("SELF-TEST OK: GUI + Qt + Apple MPS + ONNX Runtime load order")
        return 0
    except Exception as exc:
        logger.error("GUI runtime self-test failed: %s", exc, exc_info=True)
        _emit_self_test_message(f"SELF-TEST FAILED: GUI runtime load order: {exc}")
        return 1


def main():
    """主入口函数"""
    from src.model_profile_runtime_probe import (
        MODEL_PROFILE_RUNTIME_PROBE_SWITCH,
        run_model_profile_runtime_probe,
    )

    if MODEL_PROFILE_RUNTIME_PROBE_SWITCH in sys.argv:
        probe_index = sys.argv.index(MODEL_PROFILE_RUNTIME_PROBE_SWITCH)
        probe_arguments = sys.argv[probe_index + 1 :]
        if len(probe_arguments) != 1:
            print(
                f"{MODEL_PROFILE_RUNTIME_PROBE_SWITCH} requires exactly one profile ID",
                file=sys.stderr,
            )
            exit_code = 2
        else:
            exit_code = run_model_profile_runtime_probe(probe_arguments[0])
        sys.exit(exit_code)
    if _is_web_api_runtime():
        backend_arguments = list(sys.argv[1:])
        if "--web-api" in backend_arguments:
            backend_arguments.remove("--web-api")
        from src.web_api.__main__ import main as run_web_api

        sys.exit(run_web_api(backend_arguments))

    # Set console encoding before any localized CLI output.
    setup_chinese_environment()

    if "-h" in sys.argv or "--help" in sys.argv:
        from src.i18n.translator import t

        print(
            f"{t('cli.usage')}: python -m src.main [--self-test] [--self-test-no-load] "
            "[--self-test-gui-runtime] [--web-api ...]\n"
            "\n"
            f"{t('cli.options')}:\n"
            f"  -h, --help          {t('cli.help')}\n"
            f"  --self-test         {t('cli.self_test')}\n"
            f"  --self-test-no-load {t('cli.self_test_no_load')}\n"
            "  --self-test-gui-runtime  Validate Qt + Apple Metal (MPS) runtime\n"
            "  --web-api           Run the local inference HTTP service"
        )
        sys.exit(0)
    if "--self-test-no-load" in sys.argv:
        sys.exit(
            _run_self_test(
                success_message="SELF-TEST OK: YourMT3+ available without model load",
                load_model=False,
            )
        )
    if "--self-test" in sys.argv:
        sys.exit(_run_self_test())
    if "--self-test-gui-runtime" in sys.argv:
        sys.exit(_run_gui_runtime_self_test())

    # 设置日志
    logger = setup_logger(log_dir=str(get_logs_dir()), level=logging.DEBUG)

    try:
        _prepare_torch_runtime_before_pyqt()
    except Exception:
        logger.critical(
            "Required desktop runtime failed before PyQt startup",
            exc_info=True,
        )
        raise

    # 设置所有 src.* 模块的日志级别为 DEBUG，这样子模块也会输出详细日志
    src_logger = logging.getLogger("src")
    src_logger.setLevel(logging.DEBUG)
    # 禁止向 root logger 传播，避免第三方库注入的处理器产生重复输出
    src_logger.propagate = False
    # 为 src logger 添加相同的处理器（如果没有的话）
    for handler in logger.handlers:
        if handler not in src_logger.handlers:
            src_logger.addHandler(handler)

    from src.i18n.translator import t

    logger.info(t("startup.application_starting"))

    try:
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QFont, QFontDatabase

        from src.gui.main_window import MainWindow
        from src.models.data_models import Config

        # 保留分数缩放，让 Qt 按每块屏幕的逻辑像素完成布局。
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )

        # 创建应用程序
        app = QApplication(sys.argv)
        app.setApplicationName(t("app.name"))
        app.setApplicationVersion(__version__)
        app.setOrganizationName("mason369")

        # 应用Fusion样式
        app.setStyle("Fusion")

        # 设置中文字体和Emoji字体（确保中文及图标正确显示）
        available = QFontDatabase.families()
        ui_font_family = "sans-serif"
        for family in ("PingFang SC", "Noto Sans CJK SC", "Ubuntu", "DejaVu Sans"):
            if family in available:
                ui_font_family = family
                logger.info(t("startup.app_font_selected", font=family))
                break
        ui_font = QFont(ui_font_family, 10)
        app.setFont(ui_font)

        for emoji_font in ("Apple Color Emoji", "Noto Color Emoji", "Symbola"):
            if emoji_font in available:
                QFont.insertSubstitutions(ui_font_family, [emoji_font])
                QFont.insertSubstitutions("sans-serif", [emoji_font])
                logger.info(t("startup.emoji_fallback_selected", font=emoji_font))
                break

        # 创建并显示主窗口
        config = Config()
        window = MainWindow(config)
        window.show()

        logger.info(t("startup.window_shown"))

        # 运行事件循环
        sys.exit(app.exec())

    except ImportError as e:
        logger.error(t("startup.import_pyqt_failed", error=e))
        print(t("startup.install_pyqt_hint"))
        sys.exit(1)

    except Exception as e:
        logger.error(t("startup.application_error", error=e), exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
