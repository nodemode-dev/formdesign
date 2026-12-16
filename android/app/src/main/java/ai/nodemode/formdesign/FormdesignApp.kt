package ai.nodemode.formdesign

import android.app.Application

class FormdesignApp : Application() {
    val engine: Engine by lazy { Engine(this) }
}
