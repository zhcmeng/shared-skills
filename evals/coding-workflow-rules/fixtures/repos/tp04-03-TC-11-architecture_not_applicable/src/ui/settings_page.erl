%% 设置页 UI 定义。
-module(settings_page).

-export([render/1, handle_event/2]).

%% 渲染设置页。
render(State) ->
    [
        title("设置"),
        form([
            field("theme", "主题", maps:get(theme, State, "浅色")),
            field("language", "语言", maps:get(language, State, "简体中文")),
            field("auto_save", "自动保存", maps:get(auto_save, State, "关闭"))
        ]),
        actions([
            button("save", "保存"),
            button("reset", "重置")
        ])
    ].

%% 处理点击事件。
handle_event({click, "save"}, State) ->
    {save, State};
handle_event({click, "reset"}, _State) ->
    {reset, default_state()}.

default_state() ->
    #{theme => "浅色", language => "简体中文", auto_save => "关闭"}.

title(Text) ->
    {h1, Text}.

form(Fields) ->
    {form, Fields}.

field(Name, Label, Value) ->
    {field, Name, Label, Value}.

actions(Buttons) ->
    {actions, Buttons}.

%% 按钮：标识与显示文案。
button(Id, Label) ->
    {button, Id, Label}.