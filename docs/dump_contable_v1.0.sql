--
-- PostgreSQL database dump
--

\restrict Q8VhbuZ0LfIJ6CfU0O18S2fEooUOmxc4ARtTiT0XrhAoCCePzxSYXfEmQ27ldBp

-- Dumped from database version 18.7 (Debian 18.7-1.pgdg13+5)
-- Dumped by pg_dump version 18.7 (Debian 18.7-1.pgdg13+5)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_cuenta_cartera_id_34337c2b_fk_cuentas_cartera_id;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_creado_por_id_81e36f2f_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_comprobante_id_a96c6c10_fk_comprobantes_id;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_cliente_id_30fc3b9d_fk_clientes_id;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_anulado_por_id_89aaa60d_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.productos DROP CONSTRAINT IF EXISTS productos_cuenta_inventario_id_3237370b_fk_plan_cuentas_id;
ALTER TABLE IF EXISTS ONLY public.productos DROP CONSTRAINT IF EXISTS productos_cuenta_ingreso_id_ebe9919e_fk_plan_cuentas_id;
ALTER TABLE IF EXISTS ONLY public.productos DROP CONSTRAINT IF EXISTS productos_cuenta_costo_venta_id_fef84286_fk_plan_cuentas_id;
ALTER TABLE IF EXISTS ONLY public.plan_cuentas DROP CONSTRAINT IF EXISTS plan_cuentas_cuenta_padre_id_361ebcf0_fk_plan_cuentas_id;
ALTER TABLE IF EXISTS ONLY public.movimientos_inventario DROP CONSTRAINT IF EXISTS movimientos_inventario_usuario_id_2032e21e_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.movimientos_inventario DROP CONSTRAINT IF EXISTS movimientos_inventario_producto_id_07c8fa25_fk_productos_id;
ALTER TABLE IF EXISTS ONLY public.movimientos_inventario DROP CONSTRAINT IF EXISTS movimientos_inventario_lote_id_f8713c67_fk_lotes_inventario_id;
ALTER TABLE IF EXISTS ONLY public.movimientos_cartera DROP CONSTRAINT IF EXISTS movimientos_cartera_registrado_por_id_d628cfa1_fk_core_usua;
ALTER TABLE IF EXISTS ONLY public.movimientos_cartera DROP CONSTRAINT IF EXISTS movimientos_cartera_cuenta_id_f78d8c24_fk_cuentas_cartera_id;
ALTER TABLE IF EXISTS ONLY public.lotes_inventario DROP CONSTRAINT IF EXISTS lotes_inventario_proveedor_id_358f86d1_fk_proveedores_id;
ALTER TABLE IF EXISTS ONLY public.lotes_inventario DROP CONSTRAINT IF EXISTS lotes_inventario_producto_id_29dca2a4_fk_productos_id;
ALTER TABLE IF EXISTS ONLY public.lotes_inventario DROP CONSTRAINT IF EXISTS lotes_inventario_compra_id_8641398b_fk_compras_id;
ALTER TABLE IF EXISTS ONLY public.django_admin_log DROP CONSTRAINT IF EXISTS django_admin_log_user_id_c564eba6_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.django_admin_log DROP CONSTRAINT IF EXISTS django_admin_log_content_type_id_c4bce8eb_fk_django_co;
ALTER TABLE IF EXISTS ONLY public.detalle_ventas DROP CONSTRAINT IF EXISTS detalle_ventas_venta_id_a48402cb_fk_ventas_id;
ALTER TABLE IF EXISTS ONLY public.detalle_ventas DROP CONSTRAINT IF EXISTS detalle_ventas_producto_id_7c825a44_fk_productos_id;
ALTER TABLE IF EXISTS ONLY public.detalle_ventas DROP CONSTRAINT IF EXISTS detalle_ventas_lote_id_8340f638_fk_lotes_inventario_id;
ALTER TABLE IF EXISTS ONLY public.detalle_compras DROP CONSTRAINT IF EXISTS detalle_compras_producto_id_56bc442c_fk_productos_id;
ALTER TABLE IF EXISTS ONLY public.detalle_compras DROP CONSTRAINT IF EXISTS detalle_compras_compra_id_8b19c9c6_fk_compras_id;
ALTER TABLE IF EXISTS ONLY public.cuentas_cartera DROP CONSTRAINT IF EXISTS cuentas_cartera_proveedor_id_0f68617e_fk_proveedores_id;
ALTER TABLE IF EXISTS ONLY public.cuentas_cartera DROP CONSTRAINT IF EXISTS cuentas_cartera_creado_por_id_1d31fd6e_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.cuentas_cartera DROP CONSTRAINT IF EXISTS cuentas_cartera_comprobante_id_1d9f536b_fk_comprobantes_id;
ALTER TABLE IF EXISTS ONLY public.cuentas_cartera DROP CONSTRAINT IF EXISTS cuentas_cartera_cliente_id_80d2f0be_fk_clientes_id;
ALTER TABLE IF EXISTS ONLY public.core_usuario_user_permissions DROP CONSTRAINT IF EXISTS core_usuario_user_pe_usuario_id_ce4108a7_fk_core_usua;
ALTER TABLE IF EXISTS ONLY public.core_usuario_user_permissions DROP CONSTRAINT IF EXISTS core_usuario_user_pe_permission_id_7f881653_fk_auth_perm;
ALTER TABLE IF EXISTS ONLY public.core_usuario_groups DROP CONSTRAINT IF EXISTS core_usuario_groups_usuario_id_97385234_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.core_usuario_groups DROP CONSTRAINT IF EXISTS core_usuario_groups_group_id_55312a9a_fk_auth_group_id;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_proveedor_id_33645409_fk_proveedores_id;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_creado_por_id_6841ad49_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_confirmado_por_id_434d195a_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_cliente_id_684b20f3_fk_clientes_id;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_anulado_por_id_ec24bd41_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.comprobante_lineas DROP CONSTRAINT IF EXISTS comprobante_lineas_cuenta_id_9b56e6e1_fk_plan_cuentas_id;
ALTER TABLE IF EXISTS ONLY public.comprobante_lineas DROP CONSTRAINT IF EXISTS comprobante_lineas_comprobante_id_bffdd543_fk_comprobantes_id;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_recibido_por_id_5da62d36_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_proveedor_id_c6d95402_fk_proveedores_id;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_cuenta_cartera_id_d888bdd4_fk_cuentas_cartera_id;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_creado_por_id_2f0c08a8_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_comprobante_id_dcd689b6_fk_comprobantes_id;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_anulado_por_id_74ab5718_fk_core_usuario_id;
ALTER TABLE IF EXISTS ONLY public.auth_permission DROP CONSTRAINT IF EXISTS auth_permission_content_type_id_2f476e4b_fk_django_co;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissions_group_id_b120cbf9_fk_auth_group_id;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissio_permission_id_84c5c92e_fk_auth_perm;
DROP INDEX IF EXISTS public.ventas_numero_9159faf0_like;
DROP INDEX IF EXISTS public.ventas_gestion_45e2b22d;
DROP INDEX IF EXISTS public.ventas_fecha_33a45caa;
DROP INDEX IF EXISTS public.ventas_estado_171a0b52_like;
DROP INDEX IF EXISTS public.ventas_estado_171a0b52;
DROP INDEX IF EXISTS public.ventas_cuenta_cartera_id_34337c2b;
DROP INDEX IF EXISTS public.ventas_creado_por_id_81e36f2f;
DROP INDEX IF EXISTS public.ventas_comprobante_id_a96c6c10;
DROP INDEX IF EXISTS public.ventas_cliente_id_30fc3b9d;
DROP INDEX IF EXISTS public.ventas_anulado_por_id_89aaa60d;
DROP INDEX IF EXISTS public.proveedores_email_2aa930ac_like;
DROP INDEX IF EXISTS public.proveedores_codigo_d2433e3d_like;
DROP INDEX IF EXISTS public.proveedores_ci_be60b886_like;
DROP INDEX IF EXISTS public.productos_cuenta_inventario_id_3237370b;
DROP INDEX IF EXISTS public.productos_cuenta_ingreso_id_ebe9919e;
DROP INDEX IF EXISTS public.productos_cuenta_costo_venta_id_fef84286;
DROP INDEX IF EXISTS public.productos_codigo_5f5dbba0_like;
DROP INDEX IF EXISTS public.productos_categoria_15a4b1bf_like;
DROP INDEX IF EXISTS public.productos_categoria_15a4b1bf;
DROP INDEX IF EXISTS public.productos_activo_c8089491;
DROP INDEX IF EXISTS public.plan_cuentas_cuenta_padre_id_361ebcf0;
DROP INDEX IF EXISTS public.plan_cuentas_codigo_caba10c1_like;
DROP INDEX IF EXISTS public.movimientos_inventario_usuario_id_2032e21e;
DROP INDEX IF EXISTS public.movimientos_inventario_tipo_def93c81_like;
DROP INDEX IF EXISTS public.movimientos_inventario_tipo_def93c81;
DROP INDEX IF EXISTS public.movimientos_inventario_producto_id_07c8fa25;
DROP INDEX IF EXISTS public.movimientos_inventario_lote_id_f8713c67;
DROP INDEX IF EXISTS public.movimientos_inventario_fecha_0bd5a2e0;
DROP INDEX IF EXISTS public.movimientos_cartera_registrado_por_id_d628cfa1;
DROP INDEX IF EXISTS public.movimientos_cartera_fecha_8544cde4;
DROP INDEX IF EXISTS public.movimientos_cartera_cuenta_id_f78d8c24;
DROP INDEX IF EXISTS public.lotes_inventario_proveedor_id_358f86d1;
DROP INDEX IF EXISTS public.lotes_inventario_producto_id_29dca2a4;
DROP INDEX IF EXISTS public.lotes_inventario_numero_lote_e73ddd51_like;
DROP INDEX IF EXISTS public.lotes_inventario_fecha_ingreso_c565ec4d;
DROP INDEX IF EXISTS public.lotes_inventario_fecha_caducidad_1207c5ca;
DROP INDEX IF EXISTS public.lotes_inventario_estado_01ab57b6_like;
DROP INDEX IF EXISTS public.lotes_inventario_estado_01ab57b6;
DROP INDEX IF EXISTS public.lotes_inventario_compra_id_8641398b;
DROP INDEX IF EXISTS public.informacion_empresa_nit_2dbdb71a_like;
DROP INDEX IF EXISTS public.django_session_session_key_c0390e0f_like;
DROP INDEX IF EXISTS public.django_session_expire_date_a5c62663;
DROP INDEX IF EXISTS public.django_admin_log_user_id_c564eba6;
DROP INDEX IF EXISTS public.django_admin_log_content_type_id_c4bce8eb;
DROP INDEX IF EXISTS public.detalle_ventas_venta_id_a48402cb;
DROP INDEX IF EXISTS public.detalle_ventas_producto_id_7c825a44;
DROP INDEX IF EXISTS public.detalle_ventas_lote_id_8340f638;
DROP INDEX IF EXISTS public.detalle_compras_producto_id_56bc442c;
DROP INDEX IF EXISTS public.detalle_compras_compra_id_8b19c9c6;
DROP INDEX IF EXISTS public.cuentas_cartera_tipo_e540e4a5_like;
DROP INDEX IF EXISTS public.cuentas_cartera_tipo_e540e4a5;
DROP INDEX IF EXISTS public.cuentas_cartera_proveedor_id_0f68617e;
DROP INDEX IF EXISTS public.cuentas_cartera_numero_documento_f7682532_like;
DROP INDEX IF EXISTS public.cuentas_cartera_fecha_vencimiento_a83c38b5;
DROP INDEX IF EXISTS public.cuentas_cartera_fecha_emision_cee60b9a;
DROP INDEX IF EXISTS public.cuentas_cartera_estado_2ec2b9d8_like;
DROP INDEX IF EXISTS public.cuentas_cartera_estado_2ec2b9d8;
DROP INDEX IF EXISTS public.cuentas_cartera_creado_por_id_1d31fd6e;
DROP INDEX IF EXISTS public.cuentas_cartera_comprobante_id_1d9f536b;
DROP INDEX IF EXISTS public.cuentas_cartera_cliente_id_80d2f0be;
DROP INDEX IF EXISTS public.core_usuario_username_87fc6a94_like;
DROP INDEX IF EXISTS public.core_usuario_user_permissions_usuario_id_ce4108a7;
DROP INDEX IF EXISTS public.core_usuario_user_permissions_permission_id_7f881653;
DROP INDEX IF EXISTS public.core_usuario_groups_usuario_id_97385234;
DROP INDEX IF EXISTS public.core_usuario_groups_group_id_55312a9a;
DROP INDEX IF EXISTS public.comprobantes_proveedor_id_33645409;
DROP INDEX IF EXISTS public.comprobantes_numero_93457656_like;
DROP INDEX IF EXISTS public.comprobantes_gestion_e867d480;
DROP INDEX IF EXISTS public.comprobantes_fecha_4c2baea5;
DROP INDEX IF EXISTS public.comprobantes_estado_72233928_like;
DROP INDEX IF EXISTS public.comprobantes_estado_72233928;
DROP INDEX IF EXISTS public.comprobantes_creado_por_id_6841ad49;
DROP INDEX IF EXISTS public.comprobantes_confirmado_por_id_434d195a;
DROP INDEX IF EXISTS public.comprobantes_cliente_id_684b20f3;
DROP INDEX IF EXISTS public.comprobantes_anulado_por_id_ec24bd41;
DROP INDEX IF EXISTS public.comprobante_lineas_cuenta_id_9b56e6e1;
DROP INDEX IF EXISTS public.comprobante_lineas_comprobante_id_bffdd543;
DROP INDEX IF EXISTS public.compras_recibido_por_id_5da62d36;
DROP INDEX IF EXISTS public.compras_proveedor_id_c6d95402;
DROP INDEX IF EXISTS public.compras_numero_d552cf5c_like;
DROP INDEX IF EXISTS public.compras_gestion_1370ea7a;
DROP INDEX IF EXISTS public.compras_fecha_9b0349b4;
DROP INDEX IF EXISTS public.compras_estado_a1cc5421_like;
DROP INDEX IF EXISTS public.compras_estado_a1cc5421;
DROP INDEX IF EXISTS public.compras_cuenta_cartera_id_d888bdd4;
DROP INDEX IF EXISTS public.compras_creado_por_id_2f0c08a8;
DROP INDEX IF EXISTS public.compras_comprobante_id_dcd689b6;
DROP INDEX IF EXISTS public.compras_anulado_por_id_74ab5718;
DROP INDEX IF EXISTS public.clientes_telefono_ab6a1e26_like;
DROP INDEX IF EXISTS public.clientes_email_c8fa8339_like;
DROP INDEX IF EXISTS public.clientes_codigo_2488c54d_like;
DROP INDEX IF EXISTS public.clientes_ci_8b79cbf5_like;
DROP INDEX IF EXISTS public.auth_permission_content_type_id_2f476e4b;
DROP INDEX IF EXISTS public.auth_group_permissions_permission_id_84c5c92e;
DROP INDEX IF EXISTS public.auth_group_permissions_group_id_b120cbf9;
DROP INDEX IF EXISTS public.auth_group_name_a6ea08ec_like;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_pkey;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS ventas_numero_key;
ALTER TABLE IF EXISTS ONLY public.ventas DROP CONSTRAINT IF EXISTS venta_secuencia_unica;
ALTER TABLE IF EXISTS ONLY public.proveedores DROP CONSTRAINT IF EXISTS proveedores_pkey;
ALTER TABLE IF EXISTS ONLY public.proveedores DROP CONSTRAINT IF EXISTS proveedores_email_key;
ALTER TABLE IF EXISTS ONLY public.proveedores DROP CONSTRAINT IF EXISTS proveedores_codigo_key;
ALTER TABLE IF EXISTS ONLY public.proveedores DROP CONSTRAINT IF EXISTS proveedores_ci_key;
ALTER TABLE IF EXISTS ONLY public.productos DROP CONSTRAINT IF EXISTS productos_pkey;
ALTER TABLE IF EXISTS ONLY public.productos DROP CONSTRAINT IF EXISTS productos_codigo_key;
ALTER TABLE IF EXISTS ONLY public.plan_cuentas DROP CONSTRAINT IF EXISTS plan_cuentas_pkey;
ALTER TABLE IF EXISTS ONLY public.plan_cuentas DROP CONSTRAINT IF EXISTS plan_cuentas_codigo_key;
ALTER TABLE IF EXISTS ONLY public.movimientos_inventario DROP CONSTRAINT IF EXISTS movimientos_inventario_pkey;
ALTER TABLE IF EXISTS ONLY public.movimientos_cartera DROP CONSTRAINT IF EXISTS movimientos_cartera_pkey;
ALTER TABLE IF EXISTS ONLY public.lotes_inventario DROP CONSTRAINT IF EXISTS lotes_inventario_pkey;
ALTER TABLE IF EXISTS ONLY public.lotes_inventario DROP CONSTRAINT IF EXISTS lotes_inventario_numero_lote_key;
ALTER TABLE IF EXISTS ONLY public.informacion_empresa DROP CONSTRAINT IF EXISTS informacion_empresa_pkey;
ALTER TABLE IF EXISTS ONLY public.informacion_empresa DROP CONSTRAINT IF EXISTS informacion_empresa_nit_key;
ALTER TABLE IF EXISTS ONLY public.django_session DROP CONSTRAINT IF EXISTS django_session_pkey;
ALTER TABLE IF EXISTS ONLY public.django_migrations DROP CONSTRAINT IF EXISTS django_migrations_pkey;
ALTER TABLE IF EXISTS ONLY public.django_content_type DROP CONSTRAINT IF EXISTS django_content_type_pkey;
ALTER TABLE IF EXISTS ONLY public.django_content_type DROP CONSTRAINT IF EXISTS django_content_type_app_label_model_76bd3d3b_uniq;
ALTER TABLE IF EXISTS ONLY public.django_admin_log DROP CONSTRAINT IF EXISTS django_admin_log_pkey;
ALTER TABLE IF EXISTS ONLY public.detalle_ventas DROP CONSTRAINT IF EXISTS detalle_ventas_pkey;
ALTER TABLE IF EXISTS ONLY public.detalle_compras DROP CONSTRAINT IF EXISTS detalle_compras_pkey;
ALTER TABLE IF EXISTS ONLY public.cuentas_cartera DROP CONSTRAINT IF EXISTS cuentas_cartera_pkey;
ALTER TABLE IF EXISTS ONLY public.cuentas_cartera DROP CONSTRAINT IF EXISTS cuentas_cartera_numero_documento_key;
ALTER TABLE IF EXISTS ONLY public.core_usuario DROP CONSTRAINT IF EXISTS core_usuario_username_key;
ALTER TABLE IF EXISTS ONLY public.core_usuario_user_permissions DROP CONSTRAINT IF EXISTS core_usuario_user_permissions_pkey;
ALTER TABLE IF EXISTS ONLY public.core_usuario_user_permissions DROP CONSTRAINT IF EXISTS core_usuario_user_permis_usuario_id_permission_id_7a048d24_uniq;
ALTER TABLE IF EXISTS ONLY public.core_usuario DROP CONSTRAINT IF EXISTS core_usuario_pkey;
ALTER TABLE IF EXISTS ONLY public.core_usuario_groups DROP CONSTRAINT IF EXISTS core_usuario_groups_usuario_id_group_id_bde3c750_uniq;
ALTER TABLE IF EXISTS ONLY public.core_usuario_groups DROP CONSTRAINT IF EXISTS core_usuario_groups_pkey;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_pkey;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobantes_numero_key;
ALTER TABLE IF EXISTS ONLY public.comprobantes DROP CONSTRAINT IF EXISTS comprobante_secuencia_unica;
ALTER TABLE IF EXISTS ONLY public.comprobante_lineas DROP CONSTRAINT IF EXISTS comprobante_lineas_pkey;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_pkey;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compras_numero_key;
ALTER TABLE IF EXISTS ONLY public.compras DROP CONSTRAINT IF EXISTS compra_secuencia_unica;
ALTER TABLE IF EXISTS ONLY public.clientes DROP CONSTRAINT IF EXISTS clientes_telefono_key;
ALTER TABLE IF EXISTS ONLY public.clientes DROP CONSTRAINT IF EXISTS clientes_pkey;
ALTER TABLE IF EXISTS ONLY public.clientes DROP CONSTRAINT IF EXISTS clientes_email_key;
ALTER TABLE IF EXISTS ONLY public.clientes DROP CONSTRAINT IF EXISTS clientes_codigo_key;
ALTER TABLE IF EXISTS ONLY public.clientes DROP CONSTRAINT IF EXISTS clientes_ci_key;
ALTER TABLE IF EXISTS ONLY public.auth_permission DROP CONSTRAINT IF EXISTS auth_permission_pkey;
ALTER TABLE IF EXISTS ONLY public.auth_permission DROP CONSTRAINT IF EXISTS auth_permission_content_type_id_codename_01ab375a_uniq;
ALTER TABLE IF EXISTS ONLY public.auth_group DROP CONSTRAINT IF EXISTS auth_group_pkey;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissions_pkey;
ALTER TABLE IF EXISTS ONLY public.auth_group_permissions DROP CONSTRAINT IF EXISTS auth_group_permissions_group_id_permission_id_0cd325b0_uniq;
ALTER TABLE IF EXISTS ONLY public.auth_group DROP CONSTRAINT IF EXISTS auth_group_name_key;
DROP TABLE IF EXISTS public.ventas;
DROP TABLE IF EXISTS public.proveedores;
DROP TABLE IF EXISTS public.productos;
DROP TABLE IF EXISTS public.plan_cuentas;
DROP TABLE IF EXISTS public.movimientos_inventario;
DROP TABLE IF EXISTS public.movimientos_cartera;
DROP TABLE IF EXISTS public.lotes_inventario;
DROP TABLE IF EXISTS public.informacion_empresa;
DROP TABLE IF EXISTS public.django_session;
DROP TABLE IF EXISTS public.django_migrations;
DROP TABLE IF EXISTS public.django_content_type;
DROP TABLE IF EXISTS public.django_admin_log;
DROP TABLE IF EXISTS public.detalle_ventas;
DROP TABLE IF EXISTS public.detalle_compras;
DROP TABLE IF EXISTS public.cuentas_cartera;
DROP TABLE IF EXISTS public.core_usuario_user_permissions;
DROP TABLE IF EXISTS public.core_usuario_groups;
DROP TABLE IF EXISTS public.core_usuario;
DROP TABLE IF EXISTS public.comprobantes;
DROP TABLE IF EXISTS public.comprobante_lineas;
DROP TABLE IF EXISTS public.compras;
DROP TABLE IF EXISTS public.clientes;
DROP TABLE IF EXISTS public.auth_permission;
DROP TABLE IF EXISTS public.auth_group_permissions;
DROP TABLE IF EXISTS public.auth_group;
SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: auth_group; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_group (
    id integer NOT NULL,
    name character varying(150) NOT NULL
);


--
-- Name: auth_group_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.auth_group ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_group_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_group_permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_group_permissions (
    id bigint NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL
);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.auth_group_permissions ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_group_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: auth_permission; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_permission (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    content_type_id integer NOT NULL,
    codename character varying(100) NOT NULL
);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.auth_permission ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.auth_permission_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: clientes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.clientes (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    codigo character varying(30) NOT NULL,
    nombre character varying(180) NOT NULL,
    activo boolean NOT NULL,
    ci character varying(30),
    ciudad character varying(100) NOT NULL,
    direccion text NOT NULL,
    email character varying(254),
    nit character varying(20),
    pais character varying(100) NOT NULL,
    telefono character varying(32),
    tipo character varying(10) NOT NULL
);


--
-- Name: clientes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.clientes ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.clientes_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: compras; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.compras (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    numero character varying(30) NOT NULL,
    correlativo integer NOT NULL,
    gestion smallint NOT NULL,
    fecha date NOT NULL,
    fecha_vencimiento date,
    numero_factura character varying(50) NOT NULL,
    con_factura boolean NOT NULL,
    condicion_pago character varying(15) NOT NULL,
    metodo_pago character varying(20) NOT NULL,
    subtotal_neto numeric(14,2) NOT NULL,
    credito_fiscal_iva numeric(14,2) NOT NULL,
    total numeric(14,2) NOT NULL,
    estado character varying(15) NOT NULL,
    observaciones text NOT NULL,
    fecha_recepcion date,
    motivo_anulacion character varying(255) NOT NULL,
    anulado_por_id bigint,
    comprobante_id bigint,
    creado_por_id bigint NOT NULL,
    cuenta_cartera_id bigint,
    proveedor_id bigint NOT NULL,
    recibido_por_id bigint,
    CONSTRAINT compra_iva_no_negativo CHECK ((credito_fiscal_iva >= 0.00)),
    CONSTRAINT compra_subtotal_no_negativo CHECK ((subtotal_neto >= 0.00)),
    CONSTRAINT compra_total_positivo CHECK ((total > 0.00)),
    CONSTRAINT compras_correlativo_check CHECK ((correlativo >= 0)),
    CONSTRAINT compras_gestion_check CHECK ((gestion >= 0))
);


--
-- Name: compras_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.compras ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.compras_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: comprobante_lineas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.comprobante_lineas (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    orden smallint NOT NULL,
    descripcion character varying(255) NOT NULL,
    debe numeric(14,2) NOT NULL,
    haber numeric(14,2) NOT NULL,
    comprobante_id bigint NOT NULL,
    cuenta_id bigint NOT NULL,
    CONSTRAINT comprobante_linea_debe_no_negativo CHECK ((debe >= 0.00)),
    CONSTRAINT comprobante_linea_haber_no_negativo CHECK ((haber >= 0.00)),
    CONSTRAINT comprobante_linea_un_solo_lado_positivo CHECK ((((debe > 0.00) AND (haber = 0.00)) OR ((debe = 0.00) AND (haber > 0.00)))),
    CONSTRAINT comprobante_lineas_orden_check CHECK ((orden >= 0))
);


--
-- Name: comprobante_lineas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.comprobante_lineas ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.comprobante_lineas_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: comprobantes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.comprobantes (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    numero character varying(30) NOT NULL,
    correlativo integer NOT NULL,
    gestion smallint NOT NULL,
    tipo character varying(15) NOT NULL,
    fecha date NOT NULL,
    concepto character varying(255) NOT NULL,
    referencia character varying(100) NOT NULL,
    estado character varying(15) NOT NULL,
    total_debe numeric(14,2) NOT NULL,
    total_haber numeric(14,2) NOT NULL,
    fecha_confirmacion timestamp with time zone,
    fecha_anulacion timestamp with time zone,
    motivo_anulacion character varying(255) NOT NULL,
    anulado_por_id bigint,
    confirmado_por_id bigint,
    creado_por_id bigint NOT NULL,
    cliente_id bigint,
    proveedor_id bigint,
    CONSTRAINT comprobante_confirmado_cuadrado CHECK (((NOT ((estado)::text = 'confirmado'::text)) OR ((total_debe = total_haber) AND (total_debe > 0.00)))),
    CONSTRAINT comprobante_estado_valido CHECK (((estado)::text = ANY ((ARRAY['borrador'::character varying, 'confirmado'::character varying, 'anulado'::character varying])::text[]))),
    CONSTRAINT comprobante_tipo_valido CHECK (((tipo)::text = ANY ((ARRAY['ingreso'::character varying, 'egreso'::character varying, 'traspaso'::character varying, 'apertura'::character varying, 'ajuste'::character varying])::text[]))),
    CONSTRAINT comprobante_total_debe_no_negativo CHECK ((total_debe >= 0.00)),
    CONSTRAINT comprobante_total_haber_no_negativo CHECK ((total_haber >= 0.00)),
    CONSTRAINT comprobante_un_solo_tercero CHECK (((cliente_id IS NULL) OR (proveedor_id IS NULL))),
    CONSTRAINT comprobantes_correlativo_check CHECK ((correlativo >= 0)),
    CONSTRAINT comprobantes_gestion_check CHECK ((gestion >= 0))
);


--
-- Name: comprobantes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.comprobantes ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.comprobantes_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: core_usuario; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.core_usuario (
    id bigint NOT NULL,
    password character varying(128) NOT NULL,
    last_login timestamp with time zone,
    is_superuser boolean NOT NULL,
    username character varying(150) NOT NULL,
    first_name character varying(150) NOT NULL,
    last_name character varying(150) NOT NULL,
    email character varying(254) NOT NULL,
    is_staff boolean NOT NULL,
    is_active boolean NOT NULL,
    date_joined timestamp with time zone NOT NULL,
    rol character varying(20) NOT NULL
);


--
-- Name: core_usuario_groups; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.core_usuario_groups (
    id bigint NOT NULL,
    usuario_id bigint NOT NULL,
    group_id integer NOT NULL
);


--
-- Name: core_usuario_groups_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.core_usuario_groups ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.core_usuario_groups_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: core_usuario_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.core_usuario ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.core_usuario_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: core_usuario_user_permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.core_usuario_user_permissions (
    id bigint NOT NULL,
    usuario_id bigint NOT NULL,
    permission_id integer NOT NULL
);


--
-- Name: core_usuario_user_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.core_usuario_user_permissions ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.core_usuario_user_permissions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: cuentas_cartera; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.cuentas_cartera (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    tipo character varying(15) NOT NULL,
    numero_documento character varying(40) NOT NULL,
    fecha_emision date NOT NULL,
    fecha_vencimiento date NOT NULL,
    descripcion character varying(255) NOT NULL,
    monto_total numeric(14,2) NOT NULL,
    monto_pagado numeric(14,2) NOT NULL,
    saldo_pendiente numeric(14,2) NOT NULL,
    estado character varying(15) NOT NULL,
    cliente_id bigint,
    comprobante_id bigint,
    creado_por_id bigint NOT NULL,
    proveedor_id bigint,
    CONSTRAINT cartera_monto_pagado_no_negativo CHECK ((monto_pagado >= 0.00)),
    CONSTRAINT cartera_monto_total_positivo CHECK ((monto_total > 0.00)),
    CONSTRAINT cartera_saldo_no_negativo CHECK ((saldo_pendiente >= 0.00)),
    CONSTRAINT cartera_tipo_tercero_consistente CHECK ((((cliente_id IS NOT NULL) AND (proveedor_id IS NULL) AND ((tipo)::text = 'por_cobrar'::text)) OR ((cliente_id IS NULL) AND (proveedor_id IS NOT NULL) AND ((tipo)::text = 'por_pagar'::text))))
);


--
-- Name: cuentas_cartera_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.cuentas_cartera ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.cuentas_cartera_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: detalle_compras; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.detalle_compras (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    cantidad numeric(14,2) NOT NULL,
    costo_unitario numeric(14,2) NOT NULL,
    costo_neto_unitario numeric(14,2) NOT NULL,
    subtotal numeric(14,2) NOT NULL,
    fecha_caducidad date,
    compra_id bigint NOT NULL,
    producto_id bigint NOT NULL,
    CONSTRAINT det_compra_cantidad_positiva CHECK ((cantidad > 0.00)),
    CONSTRAINT det_compra_costo_positivo CHECK ((costo_unitario > 0.00)),
    CONSTRAINT det_compra_subtotal_positivo CHECK ((subtotal > 0.00))
);


--
-- Name: detalle_compras_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.detalle_compras ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.detalle_compras_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: detalle_ventas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.detalle_ventas (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    cantidad numeric(14,2) NOT NULL,
    precio_unitario numeric(14,2) NOT NULL,
    costo_unitario_peps numeric(14,2) NOT NULL,
    subtotal numeric(14,2) NOT NULL,
    costo_total numeric(14,2) NOT NULL,
    lote_id bigint NOT NULL,
    producto_id bigint NOT NULL,
    venta_id bigint NOT NULL,
    CONSTRAINT det_venta_cantidad_positiva CHECK ((cantidad > 0.00)),
    CONSTRAINT det_venta_costo_peps_no_negativo CHECK ((costo_unitario_peps >= 0.00)),
    CONSTRAINT det_venta_costo_total_no_negativo CHECK ((costo_total >= 0.00)),
    CONSTRAINT det_venta_precio_positivo CHECK ((precio_unitario > 0.00)),
    CONSTRAINT det_venta_subtotal_positivo CHECK ((subtotal > 0.00))
);


--
-- Name: detalle_ventas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.detalle_ventas ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.detalle_ventas_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_admin_log; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_admin_log (
    id integer NOT NULL,
    action_time timestamp with time zone NOT NULL,
    object_id text,
    object_repr character varying(200) NOT NULL,
    action_flag smallint NOT NULL,
    change_message text NOT NULL,
    content_type_id integer,
    user_id bigint NOT NULL,
    CONSTRAINT django_admin_log_action_flag_check CHECK ((action_flag >= 0))
);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_admin_log ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_admin_log_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_content_type; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_content_type (
    id integer NOT NULL,
    app_label character varying(100) NOT NULL,
    model character varying(100) NOT NULL
);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_content_type ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_content_type_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_migrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_migrations (
    id bigint NOT NULL,
    app character varying(255) NOT NULL,
    name character varying(255) NOT NULL,
    applied timestamp with time zone NOT NULL
);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.django_migrations ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.django_migrations_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: django_session; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_session (
    session_key character varying(40) NOT NULL,
    session_data text NOT NULL,
    expire_date timestamp with time zone NOT NULL
);


--
-- Name: informacion_empresa; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.informacion_empresa (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    razon_social character varying(180) NOT NULL,
    nombre_comercial character varying(180) NOT NULL,
    tipo_sociedad character varying(100) NOT NULL,
    nit character varying(20) NOT NULL,
    actividad_economica character varying(200) NOT NULL,
    direccion character varying(240) NOT NULL,
    telefono character varying(32) NOT NULL,
    correo character varying(254) NOT NULL,
    representante_legal character varying(180) NOT NULL
);


--
-- Name: informacion_empresa_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.informacion_empresa ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.informacion_empresa_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: lotes_inventario; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.lotes_inventario (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    numero_lote character varying(40) NOT NULL,
    cantidad_inicial numeric(14,2) NOT NULL,
    cantidad_actual numeric(14,2) NOT NULL,
    costo_unitario numeric(14,2) NOT NULL,
    fecha_ingreso date NOT NULL,
    fecha_caducidad date,
    estado character varying(15) NOT NULL,
    compra_id bigint,
    proveedor_id bigint,
    producto_id bigint NOT NULL,
    CONSTRAINT lote_cantidad_actual_no_negativa CHECK ((cantidad_actual >= 0.00)),
    CONSTRAINT lote_cantidad_inicial_positiva CHECK ((cantidad_inicial > 0.00)),
    CONSTRAINT lote_costo_no_negativo CHECK ((costo_unitario >= 0.00))
);


--
-- Name: lotes_inventario_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.lotes_inventario ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.lotes_inventario_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: movimientos_cartera; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.movimientos_cartera (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    fecha date NOT NULL,
    monto numeric(14,2) NOT NULL,
    metodo_pago character varying(20) NOT NULL,
    referencia character varying(80) NOT NULL,
    observacion character varying(255) NOT NULL,
    cuenta_id bigint NOT NULL,
    registrado_por_id bigint NOT NULL,
    CONSTRAINT mov_cartera_monto_positivo CHECK ((monto > 0.00))
);


--
-- Name: movimientos_cartera_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.movimientos_cartera ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.movimientos_cartera_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: movimientos_inventario; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.movimientos_inventario (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    tipo character varying(20) NOT NULL,
    cantidad numeric(14,2) NOT NULL,
    saldo_lote numeric(14,2) NOT NULL,
    costo_unitario numeric(14,2) NOT NULL,
    costo_total numeric(14,2) NOT NULL,
    fecha date NOT NULL,
    referencia character varying(80) NOT NULL,
    observacion character varying(255) NOT NULL,
    lote_id bigint NOT NULL,
    usuario_id bigint NOT NULL,
    producto_id bigint NOT NULL,
    CONSTRAINT mov_inv_cantidad_positiva CHECK ((cantidad > 0.00)),
    CONSTRAINT mov_inv_costo_total_no_negativo CHECK ((costo_total >= 0.00)),
    CONSTRAINT mov_inv_costo_unitario_no_negativo CHECK ((costo_unitario >= 0.00)),
    CONSTRAINT mov_inv_saldo_no_negativo CHECK ((saldo_lote >= 0.00))
);


--
-- Name: movimientos_inventario_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.movimientos_inventario ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.movimientos_inventario_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: plan_cuentas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.plan_cuentas (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    codigo character varying(255) NOT NULL,
    nombre character varying(255) NOT NULL,
    tipo_cuenta character varying(10) NOT NULL,
    subtipo character varying(255) NOT NULL,
    nivel integer NOT NULL,
    acepta_movimientos boolean NOT NULL,
    activa boolean NOT NULL,
    naturaleza character varying(10) NOT NULL,
    cuenta_padre_id bigint,
    CONSTRAINT plan_cuenta_naturaleza_valida CHECK (((naturaleza)::text = ANY ((ARRAY['deudora'::character varying, 'acreedora'::character varying])::text[]))),
    CONSTRAINT plan_cuenta_tipo_valido CHECK (((tipo_cuenta)::text = ANY ((ARRAY['activo'::character varying, 'pasivo'::character varying, 'patrimonio'::character varying, 'ingreso'::character varying, 'gasto'::character varying])::text[])))
);


--
-- Name: plan_cuentas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.plan_cuentas ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.plan_cuentas_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: productos; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.productos (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    codigo character varying(30) NOT NULL,
    nombre character varying(180) NOT NULL,
    descripcion text NOT NULL,
    categoria character varying(80) NOT NULL,
    unidad_medida character varying(20) NOT NULL,
    precio_compra numeric(14,2) NOT NULL,
    precio_venta numeric(14,2) NOT NULL,
    stock_minimo numeric(14,2) NOT NULL,
    perecedero boolean NOT NULL,
    activo boolean NOT NULL,
    cuenta_costo_venta_id bigint,
    cuenta_ingreso_id bigint,
    cuenta_inventario_id bigint,
    CONSTRAINT producto_precio_compra_no_negativo CHECK ((precio_compra >= 0.00)),
    CONSTRAINT producto_precio_venta_positivo CHECK ((precio_venta > 0.00)),
    CONSTRAINT producto_stock_minimo_no_negativo CHECK ((stock_minimo >= 0.00))
);


--
-- Name: productos_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.productos ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.productos_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: proveedores; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.proveedores (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    codigo character varying(30) NOT NULL,
    nombre character varying(180) NOT NULL,
    activo boolean NOT NULL,
    ci character varying(30),
    ciudad character varying(100) NOT NULL,
    direccion text NOT NULL,
    email character varying(254),
    nit character varying(20),
    pais character varying(100) NOT NULL,
    telefono character varying(32)
);


--
-- Name: proveedores_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.proveedores ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.proveedores_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ventas; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ventas (
    id bigint NOT NULL,
    creado timestamp with time zone NOT NULL,
    modificado timestamp with time zone NOT NULL,
    numero character varying(30) NOT NULL,
    correlativo integer NOT NULL,
    gestion smallint NOT NULL,
    fecha date NOT NULL,
    fecha_vencimiento date,
    con_factura boolean NOT NULL,
    condicion_pago character varying(15) NOT NULL,
    metodo_pago character varying(20) NOT NULL,
    subtotal_neto numeric(14,2) NOT NULL,
    debito_fiscal_iva numeric(14,2) NOT NULL,
    impuesto_it numeric(14,2) NOT NULL,
    total numeric(14,2) NOT NULL,
    costo_total_peps numeric(14,2) NOT NULL,
    estado character varying(15) NOT NULL,
    observaciones text NOT NULL,
    motivo_anulacion character varying(255) NOT NULL,
    anulado_por_id bigint,
    cliente_id bigint,
    comprobante_id bigint,
    creado_por_id bigint NOT NULL,
    cuenta_cartera_id bigint,
    CONSTRAINT venta_costo_peps_no_negativo CHECK ((costo_total_peps >= 0.00)),
    CONSTRAINT venta_it_no_negativo CHECK ((impuesto_it >= 0.00)),
    CONSTRAINT venta_iva_no_negativo CHECK ((debito_fiscal_iva >= 0.00)),
    CONSTRAINT venta_subtotal_no_negativo CHECK ((subtotal_neto >= 0.00)),
    CONSTRAINT venta_total_positivo CHECK ((total > 0.00)),
    CONSTRAINT ventas_correlativo_check CHECK ((correlativo >= 0)),
    CONSTRAINT ventas_gestion_check CHECK ((gestion >= 0))
);


--
-- Name: ventas_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ventas ALTER COLUMN id ADD GENERATED BY DEFAULT AS IDENTITY (
    SEQUENCE NAME public.ventas_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Data for Name: auth_group; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_group (id, name) FROM stdin;
\.


--
-- Data for Name: auth_group_permissions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_group_permissions (id, group_id, permission_id) FROM stdin;
\.


--
-- Data for Name: auth_permission; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_permission (id, name, content_type_id, codename) FROM stdin;
1	Can add log entry	1	add_logentry
2	Can change log entry	1	change_logentry
3	Can delete log entry	1	delete_logentry
4	Can view log entry	1	view_logentry
5	Can add permission	2	add_permission
6	Can change permission	2	change_permission
7	Can delete permission	2	delete_permission
8	Can view permission	2	view_permission
9	Can add group	3	add_group
10	Can change group	3	change_group
11	Can delete group	3	delete_group
12	Can view group	3	view_group
13	Can add content type	4	add_contenttype
14	Can change content type	4	change_contenttype
15	Can delete content type	4	delete_contenttype
16	Can view content type	4	view_contenttype
17	Can add session	5	add_session
18	Can change session	5	change_session
19	Can delete session	5	delete_session
20	Can view session	5	view_session
21	Can add user	6	add_usuario
22	Can change user	6	change_usuario
23	Can delete user	6	delete_usuario
24	Can view user	6	view_usuario
25	Can add plan cuenta	7	add_plancuenta
26	Can change plan cuenta	7	change_plancuenta
27	Can delete plan cuenta	7	delete_plancuenta
28	Can view plan cuenta	7	view_plancuenta
29	Can add comprobante	8	add_comprobante
30	Can change comprobante	8	change_comprobante
31	Can delete comprobante	8	delete_comprobante
32	Can view comprobante	8	view_comprobante
33	Can add comprobante linea	9	add_comprobantelinea
34	Can change comprobante linea	9	change_comprobantelinea
35	Can delete comprobante linea	9	delete_comprobantelinea
36	Can view comprobante linea	9	view_comprobantelinea
37	Can add información de la empresa	10	add_informacionempresa
38	Can change información de la empresa	10	change_informacionempresa
39	Can delete información de la empresa	10	delete_informacionempresa
40	Can view información de la empresa	10	view_informacionempresa
41	Can add cliente	11	add_cliente
42	Can change cliente	11	change_cliente
43	Can delete cliente	11	delete_cliente
44	Can view cliente	11	view_cliente
45	Can add proveedor	12	add_proveedor
46	Can change proveedor	12	change_proveedor
47	Can delete proveedor	12	delete_proveedor
48	Can view proveedor	12	view_proveedor
49	Can add cuenta cartera	13	add_cuentacartera
50	Can change cuenta cartera	13	change_cuentacartera
51	Can delete cuenta cartera	13	delete_cuentacartera
52	Can view cuenta cartera	13	view_cuentacartera
53	Can add movimiento cartera	14	add_movimientocartera
54	Can change movimiento cartera	14	change_movimientocartera
55	Can delete movimiento cartera	14	delete_movimientocartera
56	Can view movimiento cartera	14	view_movimientocartera
57	Can add compra	15	add_compra
58	Can change compra	15	change_compra
59	Can delete compra	15	delete_compra
60	Can view compra	15	view_compra
61	Can add lote inventario	16	add_loteinventario
62	Can change lote inventario	16	change_loteinventario
63	Can delete lote inventario	16	delete_loteinventario
64	Can view lote inventario	16	view_loteinventario
65	Can add producto	17	add_producto
66	Can change producto	17	change_producto
67	Can delete producto	17	delete_producto
68	Can view producto	17	view_producto
69	Can add movimiento inventario	18	add_movimientoinventario
70	Can change movimiento inventario	18	change_movimientoinventario
71	Can delete movimiento inventario	18	delete_movimientoinventario
72	Can view movimiento inventario	18	view_movimientoinventario
73	Can add detalle compra	19	add_detallecompra
74	Can change detalle compra	19	change_detallecompra
75	Can delete detalle compra	19	delete_detallecompra
76	Can view detalle compra	19	view_detallecompra
77	Can add venta	20	add_venta
78	Can change venta	20	change_venta
79	Can delete venta	20	delete_venta
80	Can view venta	20	view_venta
81	Can add detalle venta	21	add_detalleventa
82	Can change detalle venta	21	change_detalleventa
83	Can delete detalle venta	21	delete_detalleventa
84	Can view detalle venta	21	view_detalleventa
\.


--
-- Data for Name: clientes; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.clientes (id, creado, modificado, codigo, nombre, activo, ci, ciudad, direccion, email, nit, pais, telefono, tipo) FROM stdin;
1	2026-12-16 00:04:37.725461+00	2026-12-16 00:04:37.725489+00	J05-CLI-001	Cliente ficticio J-05	t	\N	La Paz		\N	\N	Bolivia	\N	empresa
2	2026-12-18 23:46:16.42506+00	2026-12-18 23:46:16.425096+00	CLI-002	Distribuidora Illimani S.R.L.	t	\N	La Paz		cobranzas@illimani.example	4019283746	Bolivia	22451010	empresa
3	2026-12-18 23:46:16.430879+00	2026-12-18 23:46:16.43091+00	CLI-003	María Fernanda Quispe	t	6789123 LP	El Alto		mquispe@example.com	\N	Bolivia	71234567	persona
\.


--
-- Data for Name: compras; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.compras (id, creado, modificado, numero, correlativo, gestion, fecha, fecha_vencimiento, numero_factura, con_factura, condicion_pago, metodo_pago, subtotal_neto, credito_fiscal_iva, total, estado, observaciones, fecha_recepcion, motivo_anulacion, anulado_por_id, comprobante_id, creado_por_id, cuenta_cartera_id, proveedor_id, recibido_por_id) FROM stdin;
1	2026-12-19 00:13:14.956021+00	2026-12-19 00:13:15.092296+00	COMP-2026-00001	1	2026	2026-12-13	\N	FAC-COMP-1001	t	contado	transferencia	1365.90	204.10	1570.00	recibida	Abastecimiento inicial orgánico (seed)	2026-12-13		\N	26	3	\N	1	3
2	2026-12-19 00:13:15.107269+00	2026-12-19 00:13:15.217977+00	COMP-2026-00002	2	2026	2026-12-15	2027-01-17	FAC-COMP-1002	t	credito	transferencia	1263.24	188.76	1452.00	recibida	Compra a crédito con factura (seed)	2026-12-15		\N	27	3	7	2	3
\.


--
-- Data for Name: comprobante_lineas; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.comprobante_lineas (id, creado, modificado, orden, descripcion, debe, haber, comprobante_id, cuenta_id) FROM stdin;
1	2026-12-16 00:04:37.773204+00	2026-12-16 00:04:37.773231+00	1	Aporte inicial de capital en efectivo	100000.00	0.00	1	4
2	2026-12-16 00:04:37.773297+00	2026-12-16 00:04:37.773308+00	2	Aporte inicial de capital en efectivo	0.00	100000.00	1	43
3	2026-12-16 00:04:37.802907+00	2026-12-16 00:04:37.802938+00	1	Deposito de efectivo en cuenta bancaria	60000.00	0.00	2	6
4	2026-12-16 00:04:37.803012+00	2026-12-16 00:04:37.803024+00	2	Deposito de efectivo en cuenta bancaria	0.00	60000.00	2	4
5	2026-12-16 00:04:37.829857+00	2026-12-16 00:04:37.829889+00	1	Compra de muebles y enseres pagada por banco	9000.00	0.00	3	19
6	2026-12-16 00:04:37.829968+00	2026-12-16 00:04:37.829981+00	2	Compra de muebles y enseres pagada por banco	0.00	9000.00	3	6
7	2026-12-16 00:04:37.858726+00	2026-12-16 00:04:37.858757+00	1	Compra de equipo de computacion pagada por banco	7500.00	0.00	4	21
8	2026-12-16 00:04:37.858832+00	2026-12-16 00:04:37.858845+00	2	Compra de equipo de computacion pagada por banco	0.00	7500.00	4	6
9	2026-12-16 00:04:37.890649+00	2026-12-16 00:04:37.890681+00	1	Compra de mercaderia a credito	20000.00	0.00	5	16
10	2026-12-16 00:04:37.890801+00	2026-12-16 00:04:37.890815+00	2	Compra de mercaderia a credito	0.00	20000.00	5	25
11	2026-12-16 00:04:37.91949+00	2026-12-16 00:04:37.91952+00	1	Compra de mercaderia pagada por banco	10000.00	0.00	6	16
12	2026-12-16 00:04:37.919606+00	2026-12-16 00:04:37.919619+00	2	Compra de mercaderia pagada por banco	0.00	10000.00	6	6
13	2026-12-16 00:04:37.947753+00	2026-12-16 00:04:37.947784+00	1	Venta al contado en caja	8000.00	0.00	7	4
14	2026-12-16 00:04:37.947872+00	2026-12-16 00:04:37.947884+00	2	Venta al contado en caja	0.00	8000.00	7	51
15	2026-12-16 00:04:37.976542+00	2026-12-16 00:04:37.976572+00	1	Costo de mercaderia de la venta J05-007	4800.00	0.00	8	56
16	2026-12-16 00:04:37.976663+00	2026-12-16 00:04:37.976677+00	2	Costo de mercaderia de la venta J05-007	0.00	4800.00	8	16
17	2026-12-16 00:04:38.009306+00	2026-12-16 00:04:38.009336+00	1	Venta a credito a cliente	5500.00	0.00	9	8
18	2026-12-16 00:04:38.009413+00	2026-12-16 00:04:38.009425+00	2	Venta a credito a cliente	0.00	5500.00	9	51
19	2026-12-16 00:04:38.039253+00	2026-12-16 00:04:38.039291+00	1	Costo de mercaderia de la venta J05-009	3300.00	0.00	10	56
20	2026-12-16 00:04:38.03937+00	2026-12-16 00:04:38.039383+00	2	Costo de mercaderia de la venta J05-009	0.00	3300.00	10	16
21	2026-12-16 00:04:38.069635+00	2026-12-16 00:04:38.069666+00	1	Cobro parcial de cuenta por cobrar por banco	3000.00	0.00	11	6
22	2026-12-16 00:04:38.069792+00	2026-12-16 00:04:38.069805+00	2	Cobro parcial de cuenta por cobrar por banco	0.00	3000.00	11	8
23	2026-12-16 00:04:38.099292+00	2026-12-16 00:04:38.099324+00	1	Venta cobrada mediante banco	10500.00	0.00	12	6
24	2026-12-16 00:04:38.099403+00	2026-12-16 00:04:38.099416+00	2	Venta cobrada mediante banco	0.00	10500.00	12	51
25	2026-12-16 00:04:38.126632+00	2026-12-16 00:04:38.126663+00	1	Costo de mercaderia de la venta J05-012	6300.00	0.00	13	56
26	2026-12-16 00:04:38.12678+00	2026-12-16 00:04:38.126794+00	2	Costo de mercaderia de la venta J05-012	0.00	6300.00	13	16
27	2026-12-16 00:04:38.157739+00	2026-12-16 00:04:38.157772+00	1	Pago parcial a proveedor mediante banco	7000.00	0.00	14	25
28	2026-12-16 00:04:38.157851+00	2026-12-16 00:04:38.157864+00	2	Pago parcial a proveedor mediante banco	0.00	7000.00	14	6
29	2026-12-16 00:04:38.185482+00	2026-12-16 00:04:38.185512+00	1	Pago de alquiler del periodo	3500.00	0.00	15	67
30	2026-12-16 00:04:38.185588+00	2026-12-16 00:04:38.185601+00	2	Pago de alquiler del periodo	0.00	3500.00	15	6
31	2026-12-16 00:04:38.213171+00	2026-12-16 00:04:38.213202+00	1	Pago de servicios basicos	800.00	0.00	16	68
32	2026-12-16 00:04:38.213281+00	2026-12-16 00:04:38.213294+00	2	Pago de servicios basicos	0.00	800.00	16	6
33	2026-12-16 00:04:38.24077+00	2026-12-16 00:04:38.240801+00	1	Devengamiento de sueldos del periodo	4000.00	0.00	17	73
34	2026-12-16 00:04:38.24088+00	2026-12-16 00:04:38.240893+00	2	Devengamiento de sueldos del periodo	0.00	4000.00	17	28
35	2026-12-16 00:04:38.268194+00	2026-12-16 00:04:38.268225+00	1	Pago parcial de sueldos devengados	3000.00	0.00	18	28
36	2026-12-16 00:04:38.268309+00	2026-12-16 00:04:38.268321+00	2	Pago parcial de sueldos devengados	0.00	3000.00	18	6
37	2026-12-16 00:04:38.295805+00	2026-12-16 00:04:38.295832+00	1	Compra de material de aseo pagada en caja	450.00	0.00	19	61
38	2026-12-16 00:04:38.295893+00	2026-12-16 00:04:38.295903+00	2	Compra de material de aseo pagada en caja	0.00	450.00	19	4
39	2026-12-16 00:04:38.322981+00	2026-12-16 00:04:38.323009+00	1	Pago de flete y transporte en caja	650.00	0.00	20	63
40	2026-12-16 00:04:38.323084+00	2026-12-16 00:04:38.323096+00	2	Pago de flete y transporte en caja	0.00	650.00	20	4
41	2026-12-16 00:04:38.352512+00	2026-12-16 00:04:38.352538+00	1	Venta a credito a cliente	4200.00	0.00	21	8
42	2026-12-16 00:04:38.3526+00	2026-12-16 00:04:38.35261+00	2	Venta a credito a cliente	0.00	4200.00	21	51
43	2026-12-16 00:04:38.379621+00	2026-12-16 00:04:38.379648+00	1	Costo de mercaderia de la venta J05-021	2520.00	0.00	22	56
44	2026-12-16 00:04:38.37979+00	2026-12-16 00:04:38.379802+00	2	Costo de mercaderia de la venta J05-021	0.00	2520.00	22	16
45	2026-12-16 00:04:38.40988+00	2026-12-16 00:04:38.409918+00	1	Cobro parcial de cliente en efectivo	3500.00	0.00	23	4
46	2026-12-16 00:04:38.410024+00	2026-12-16 00:04:38.410034+00	2	Cobro parcial de cliente en efectivo	0.00	3500.00	23	8
47	2026-12-16 00:04:38.440662+00	2026-12-16 00:04:38.440743+00	1	Pago adicional a proveedor mediante banco	5000.00	0.00	24	25
48	2026-12-16 00:04:38.440852+00	2026-12-16 00:04:38.440862+00	2	Pago adicional a proveedor mediante banco	0.00	5000.00	24	6
49	2026-12-16 00:04:38.471376+00	2026-12-16 00:04:38.471406+00	1	Compra de mercaderia adicional a credito	5000.00	0.00	25	16
50	2026-12-16 00:04:38.471491+00	2026-12-16 00:04:38.471543+00	2	Compra de mercaderia adicional a credito	0.00	5000.00	25	25
51	2026-12-19 00:13:15.074945+00	2026-12-19 00:13:15.074981+00	1	Ingreso inventario compra COMP-2026-00001	1365.90	0.00	26	16
52	2026-12-19 00:13:15.075059+00	2026-12-19 00:13:15.07507+00	2	Crédito Fiscal IVA 13% compra COMP-2026-00001	204.10	0.00	26	10
53	2026-12-19 00:13:15.075114+00	2026-12-19 00:13:15.075124+00	3	Pago transferencia compra COMP-2026-00001	0.00	1570.00	26	6
54	2026-12-19 00:13:15.188503+00	2026-12-19 00:13:15.188537+00	1	Ingreso inventario compra COMP-2026-00002	1263.24	0.00	27	16
55	2026-12-19 00:13:15.188614+00	2026-12-19 00:13:15.188625+00	2	Crédito Fiscal IVA 13% compra COMP-2026-00002	188.76	0.00	27	10
56	2026-12-19 00:13:15.188671+00	2026-12-19 00:13:15.188681+00	3	Cuenta por pagar proveedor Alimentos Andinos S.A.	0.00	1452.00	27	25
57	2026-12-19 00:13:15.309808+00	2026-12-19 00:13:15.309838+00	1	Cobro efectivo venta VTA-2026-00001	230.00	0.00	28	4
58	2026-12-19 00:13:15.30999+00	2026-12-19 00:13:15.310013+00	2	Ingreso por venta VTA-2026-00001	0.00	200.10	28	51
59	2026-12-19 00:13:15.310056+00	2026-12-19 00:13:15.310067+00	3	Débito Fiscal IVA 13% venta VTA-2026-00001	0.00	29.90	28	38
60	2026-12-19 00:13:15.310109+00	2026-12-19 00:13:15.310119+00	4	Gasto IT 3% venta VTA-2026-00001	6.90	0.00	28	72
61	2026-12-19 00:13:15.310163+00	2026-12-19 00:13:15.310175+00	5	IT por pagar 3% venta VTA-2026-00001	0.00	6.90	28	35
62	2026-12-19 00:13:15.310223+00	2026-12-19 00:13:15.310234+00	6	Costo de mercaderías vendidas VTA-2026-00001	125.28	0.00	28	56
63	2026-12-19 00:13:15.310306+00	2026-12-19 00:13:15.310314+00	7	Salida PEPS inventario venta VTA-2026-00001	0.00	125.28	28	16
64	2026-12-19 00:13:15.406268+00	2026-12-19 00:13:15.406293+00	1	Cuenta por cobrar Cliente ficticio J-05	414.00	0.00	29	8
65	2026-12-19 00:13:15.406351+00	2026-12-19 00:13:15.40636+00	2	Ingreso por venta VTA-2026-00002	0.00	360.18	29	51
66	2026-12-19 00:13:15.406394+00	2026-12-19 00:13:15.406402+00	3	Débito Fiscal IVA 13% venta VTA-2026-00002	0.00	53.82	29	38
67	2026-12-19 00:13:15.406435+00	2026-12-19 00:13:15.406443+00	4	Gasto IT 3% venta VTA-2026-00002	12.42	0.00	29	72
68	2026-12-19 00:13:15.406476+00	2026-12-19 00:13:15.406485+00	5	IT por pagar 3% venta VTA-2026-00002	0.00	12.42	29	35
69	2026-12-19 00:13:15.406516+00	2026-12-19 00:13:15.406524+00	6	Costo de mercaderías vendidas VTA-2026-00002	224.46	0.00	29	56
70	2026-12-19 00:13:15.406556+00	2026-12-19 00:13:15.406563+00	7	Salida PEPS inventario venta VTA-2026-00002	0.00	224.46	29	16
\.


--
-- Data for Name: comprobantes; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.comprobantes (id, creado, modificado, numero, correlativo, gestion, tipo, fecha, concepto, referencia, estado, total_debe, total_haber, fecha_confirmacion, fecha_anulacion, motivo_anulacion, anulado_por_id, confirmado_por_id, creado_por_id, cliente_id, proveedor_id) FROM stdin;
1	2026-12-16 00:04:37.766066+00	2026-12-16 00:04:37.766093+00	APE-2026-00001	1	2026	apertura	2026-12-08	Aporte inicial de capital en efectivo	J05-001	confirmado	100000.00	100000.00	2026-12-16 00:04:37.765393+00	\N		\N	2	2	\N	\N
2	2026-12-16 00:04:37.798843+00	2026-12-16 00:04:37.798871+00	TRA-2026-00001	1	2026	traspaso	2026-12-08	Deposito de efectivo en cuenta bancaria	J05-002	confirmado	60000.00	60000.00	2026-12-16 00:04:37.798331+00	\N		\N	2	2	\N	\N
3	2026-12-16 00:04:37.825271+00	2026-12-16 00:04:37.825298+00	EGR-2026-00001	1	2026	egreso	2026-12-08	Compra de muebles y enseres pagada por banco	J05-003	confirmado	9000.00	9000.00	2026-12-16 00:04:37.824754+00	\N		\N	2	2	\N	\N
4	2026-12-16 00:04:37.854179+00	2026-12-16 00:04:37.854208+00	EGR-2026-00002	2	2026	egreso	2026-12-08	Compra de equipo de computacion pagada por banco	J05-004	confirmado	7500.00	7500.00	2026-12-16 00:04:37.853654+00	\N		\N	2	2	\N	\N
5	2026-12-16 00:04:37.886134+00	2026-12-16 00:04:37.886162+00	EGR-2026-00003	3	2026	egreso	2026-12-09	Compra de mercaderia a credito	J05-005	confirmado	20000.00	20000.00	2026-12-16 00:04:37.885571+00	\N		\N	2	2	\N	1
6	2026-12-16 00:04:37.915076+00	2026-12-16 00:04:37.915104+00	EGR-2026-00004	4	2026	egreso	2026-12-09	Compra de mercaderia pagada por banco	J05-006	confirmado	10000.00	10000.00	2026-12-16 00:04:37.91456+00	\N		\N	2	2	\N	\N
7	2026-12-16 00:04:37.943267+00	2026-12-16 00:04:37.943294+00	ING-2026-00001	1	2026	ingreso	2026-12-09	Venta al contado en caja	J05-007	confirmado	8000.00	8000.00	2026-12-16 00:04:37.942718+00	\N		\N	2	2	\N	\N
8	2026-12-16 00:04:37.97199+00	2026-12-16 00:04:37.972032+00	EGR-2026-00005	5	2026	egreso	2026-12-09	Costo de mercaderia de la venta J05-007	J05-008	confirmado	4800.00	4800.00	2026-12-16 00:04:37.971475+00	\N		\N	2	2	\N	\N
9	2026-12-16 00:04:38.004573+00	2026-12-16 00:04:38.004601+00	ING-2026-00002	2	2026	ingreso	2026-12-09	Venta a credito a cliente	J05-009	confirmado	5500.00	5500.00	2026-12-16 00:04:38.004082+00	\N		\N	2	2	1	\N
10	2026-12-16 00:04:38.034868+00	2026-12-16 00:04:38.034896+00	EGR-2026-00006	6	2026	egreso	2026-12-09	Costo de mercaderia de la venta J05-009	J05-010	confirmado	3300.00	3300.00	2026-12-16 00:04:38.03434+00	\N		\N	2	2	\N	\N
11	2026-12-16 00:04:38.065402+00	2026-12-16 00:04:38.065429+00	TRA-2026-00002	2	2026	traspaso	2026-12-10	Cobro parcial de cuenta por cobrar por banco	J05-011	confirmado	3000.00	3000.00	2026-12-16 00:04:38.06491+00	\N		\N	2	2	1	\N
12	2026-12-16 00:04:38.094901+00	2026-12-16 00:04:38.094929+00	ING-2026-00003	3	2026	ingreso	2026-12-10	Venta cobrada mediante banco	J05-012	confirmado	10500.00	10500.00	2026-12-16 00:04:38.094385+00	\N		\N	2	2	\N	\N
13	2026-12-16 00:04:38.122604+00	2026-12-16 00:04:38.122631+00	EGR-2026-00007	7	2026	egreso	2026-12-10	Costo de mercaderia de la venta J05-012	J05-013	confirmado	6300.00	6300.00	2026-12-16 00:04:38.122114+00	\N		\N	2	2	\N	\N
14	2026-12-16 00:04:38.153199+00	2026-12-16 00:04:38.153226+00	EGR-2026-00008	8	2026	egreso	2026-12-10	Pago parcial a proveedor mediante banco	J05-014	confirmado	7000.00	7000.00	2026-12-16 00:04:38.152678+00	\N		\N	2	2	\N	1
15	2026-12-16 00:04:38.181062+00	2026-12-16 00:04:38.181092+00	EGR-2026-00009	9	2026	egreso	2026-12-11	Pago de alquiler del periodo	J05-015	confirmado	3500.00	3500.00	2026-12-16 00:04:38.180541+00	\N		\N	2	2	\N	\N
16	2026-12-16 00:04:38.208959+00	2026-12-16 00:04:38.208987+00	EGR-2026-00010	10	2026	egreso	2026-12-11	Pago de servicios basicos	J05-016	confirmado	800.00	800.00	2026-12-16 00:04:38.208425+00	\N		\N	2	2	\N	\N
17	2026-12-16 00:04:38.236417+00	2026-12-16 00:04:38.236443+00	EGR-2026-00011	11	2026	egreso	2026-12-11	Devengamiento de sueldos del periodo	J05-017	confirmado	4000.00	4000.00	2026-12-16 00:04:38.235933+00	\N		\N	2	2	\N	\N
18	2026-12-16 00:04:38.264006+00	2026-12-16 00:04:38.264033+00	EGR-2026-00012	12	2026	egreso	2026-12-12	Pago parcial de sueldos devengados	J05-018	confirmado	3000.00	3000.00	2026-12-16 00:04:38.263489+00	\N		\N	2	2	\N	\N
19	2026-12-16 00:04:38.291492+00	2026-12-16 00:04:38.291516+00	EGR-2026-00013	13	2026	egreso	2026-12-12	Compra de material de aseo pagada en caja	J05-019	confirmado	450.00	450.00	2026-12-16 00:04:38.291003+00	\N		\N	2	2	\N	\N
20	2026-12-16 00:04:38.318743+00	2026-12-16 00:04:38.318767+00	EGR-2026-00014	14	2026	egreso	2026-12-12	Pago de flete y transporte en caja	J05-020	confirmado	650.00	650.00	2026-12-16 00:04:38.318265+00	\N		\N	2	2	\N	\N
21	2026-12-16 00:04:38.348218+00	2026-12-16 00:04:38.348241+00	ING-2026-00004	4	2026	ingreso	2026-12-13	Venta a credito a cliente	J05-021	confirmado	4200.00	4200.00	2026-12-16 00:04:38.347743+00	\N		\N	2	2	1	\N
22	2026-12-16 00:04:38.375449+00	2026-12-16 00:04:38.375472+00	EGR-2026-00015	15	2026	egreso	2026-12-13	Costo de mercaderia de la venta J05-021	J05-022	confirmado	2520.00	2520.00	2026-12-16 00:04:38.374996+00	\N		\N	2	2	\N	\N
23	2026-12-16 00:04:38.405369+00	2026-12-16 00:04:38.405392+00	TRA-2026-00003	3	2026	traspaso	2026-12-13	Cobro parcial de cliente en efectivo	J05-023	confirmado	3500.00	3500.00	2026-12-16 00:04:38.404877+00	\N		\N	2	2	1	\N
24	2026-12-16 00:04:38.436048+00	2026-12-16 00:04:38.436075+00	EGR-2026-00016	16	2026	egreso	2026-12-14	Pago adicional a proveedor mediante banco	J05-024	confirmado	5000.00	5000.00	2026-12-16 00:04:38.435438+00	\N		\N	2	2	\N	1
25	2026-12-16 00:04:38.46675+00	2026-12-16 00:04:38.466776+00	EGR-2026-00017	17	2026	egreso	2026-12-14	Compra de mercaderia adicional a credito	J05-025	confirmado	5000.00	5000.00	2026-12-16 00:04:38.466262+00	\N		\N	2	2	\N	1
26	2026-12-19 00:13:15.068842+00	2026-12-19 00:13:15.068879+00	EGR-2026-00018	18	2026	egreso	2026-12-13	Compra COMP-2026-00001 - Proveedor ficticio J-05	FAC-COMP-1001	confirmado	1570.00	1570.00	2026-12-19 00:13:15.068132+00	\N		\N	3	3	\N	1
27	2026-12-19 00:13:15.18374+00	2026-12-19 00:13:15.183767+00	TRA-2026-00004	4	2026	traspaso	2026-12-15	Compra COMP-2026-00002 - Alimentos Andinos S.A.	FAC-COMP-1002	confirmado	1452.00	1452.00	2026-12-19 00:13:15.183208+00	\N		\N	3	3	\N	2
28	2026-12-19 00:13:15.305266+00	2026-12-19 00:13:15.305291+00	ING-2026-00005	5	2026	ingreso	2026-12-16	Venta POS VTA-2026-00001	VTA-2026-00001	confirmado	362.18	362.18	2026-12-19 00:13:15.304828+00	\N		\N	3	3	\N	\N
29	2026-12-19 00:13:15.402126+00	2026-12-19 00:13:15.402149+00	TRA-2026-00005	5	2026	traspaso	2026-12-17	Venta POS VTA-2026-00002 - Cliente ficticio J-05	VTA-2026-00002	confirmado	650.88	650.88	2026-12-19 00:13:15.401515+00	\N		\N	3	3	1	\N
\.


--
-- Data for Name: core_usuario; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.core_usuario (id, password, last_login, is_superuser, username, first_name, last_name, email, is_staff, is_active, date_joined, rol) FROM stdin;
2	!TLmiWEbChIuYDp6deVpXa0z7Iq08OwJTtRESkx3E	\N	f	datos_prueba_f08				f	f	2026-12-16 00:04:37.713853+00	contador
3	pbkdf2_sha256$1000000$alcqjBhMNAvvdsU9FTGZQN$Dw1Ekrz/uoi6IK0CcUFLBCbvfGWugraaM2UC7P+inXQ=	2026-12-20 19:14:14.424554+00	t	pedro	Pedro	López	pedro@zentra.local	t	t	2026-12-16 00:04:40.23155+00	admin
\.


--
-- Data for Name: core_usuario_groups; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.core_usuario_groups (id, usuario_id, group_id) FROM stdin;
\.


--
-- Data for Name: core_usuario_user_permissions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.core_usuario_user_permissions (id, usuario_id, permission_id) FROM stdin;
\.


--
-- Data for Name: cuentas_cartera; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.cuentas_cartera (id, creado, modificado, tipo, numero_documento, fecha_emision, fecha_vencimiento, descripcion, monto_total, monto_pagado, saldo_pendiente, estado, cliente_id, comprobante_id, creado_por_id, proveedor_id) FROM stdin;
1	2026-12-18 23:46:16.456209+00	2026-12-18 23:46:16.456242+00	por_cobrar	CXC-2026-001	2026-12-03	2026-12-28	Venta a crédito de lote orgánico diciembre	3200.00	0.00	3200.00	pendiente	1	\N	3	\N
2	2026-12-18 23:46:16.467296+00	2026-12-18 23:46:16.476969+00	por_cobrar	CXC-2026-002	2026-12-01	2026-12-22	Pedido mayorista sucursal Sopocachi	5400.00	2400.00	3000.00	parcial	2	\N	3	\N
3	2026-12-18 23:46:16.487208+00	2026-12-18 23:46:16.496265+00	por_cobrar	CXC-2026-003	2026-11-25	2026-12-05	Entrega de mercadería a crédito noviembre	1200.00	1200.00	0.00	pagada	3	\N	3	\N
4	2026-12-18 23:46:16.50935+00	2026-12-18 23:46:16.509378+00	por_cobrar	CXC-2026-004	2026-11-20	2026-12-10	Saldo pendiente de nota de entrega 045	1850.00	0.00	1850.00	pendiente	2	\N	3	\N
5	2026-12-18 23:46:16.521824+00	2026-12-18 23:46:16.521855+00	por_pagar	CXP-2026-001	2026-12-02	2026-12-30	Compra de inventario para reposición diciembre	8000.00	0.00	8000.00	pendiente	\N	\N	3	1
6	2026-12-18 23:46:16.533382+00	2026-12-18 23:46:16.543053+00	por_pagar	CXP-2026-002	2026-12-01	2026-12-20	Provisión de insumos y empaques biodegradables	5000.00	2000.00	3000.00	parcial	\N	\N	3	2
7	2026-12-19 00:13:15.214588+00	2026-12-19 00:13:15.214623+00	por_pagar	CXP-COMP-2026-00002	2026-12-15	2027-01-17	Compra a crédito COMP-2026-00002 (Alimentos Andinos S.A.)	1452.00	0.00	1452.00	pendiente	\N	27	3	2
8	2026-12-19 00:13:15.43028+00	2026-12-19 00:13:15.430307+00	por_cobrar	CXC-VTA-2026-00002	2026-12-17	2027-01-17	Venta a crédito VTA-2026-00002 (Cliente ficticio J-05)	414.00	0.00	414.00	pendiente	1	29	3	\N
\.


--
-- Data for Name: detalle_compras; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.detalle_compras (id, creado, modificado, cantidad, costo_unitario, costo_neto_unitario, subtotal, fecha_caducidad, compra_id, producto_id) FROM stdin;
1	2026-12-19 00:13:14.959615+00	2026-12-19 00:13:14.959643+00	25.00	22.00	19.14	550.00	2027-06-16	1	1
2	2026-12-19 00:13:14.959774+00	2026-12-19 00:13:14.959785+00	15.00	28.00	24.36	420.00	2026-12-23	1	2
3	2026-12-19 00:13:14.959844+00	2026-12-19 00:13:14.959853+00	20.00	30.00	26.10	600.00	2027-06-16	1	3
4	2026-12-19 00:13:15.109822+00	2026-12-19 00:13:15.109855+00	30.00	18.00	15.66	540.00	2027-06-16	2	4
5	2026-12-19 00:13:15.109932+00	2026-12-19 00:13:15.109944+00	12.00	36.00	31.32	432.00	2027-06-16	2	5
6	2026-12-19 00:13:15.109993+00	2026-12-19 00:13:15.110003+00	40.00	12.00	10.44	480.00	2027-06-16	2	6
\.


--
-- Data for Name: detalle_ventas; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.detalle_ventas (id, creado, modificado, cantidad, precio_unitario, costo_unitario_peps, subtotal, costo_total, lote_id, producto_id, venta_id) FROM stdin;
1	2026-12-19 00:13:15.28238+00	2026-12-19 00:13:15.282408+00	4.00	35.00	19.14	140.00	76.56	1	1	1
2	2026-12-19 00:13:15.282477+00	2026-12-19 00:13:15.282488+00	2.00	45.00	24.36	90.00	48.72	2	2	1
3	2026-12-19 00:13:15.380048+00	2026-12-19 00:13:15.380077+00	5.00	48.00	26.10	240.00	130.50	3	3	2
4	2026-12-19 00:13:15.380149+00	2026-12-19 00:13:15.38016+00	3.00	58.00	31.32	174.00	93.96	5	5	2
\.


--
-- Data for Name: django_admin_log; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_admin_log (id, action_time, object_id, object_repr, action_flag, change_message, content_type_id, user_id) FROM stdin;
\.


--
-- Data for Name: django_content_type; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_content_type (id, app_label, model) FROM stdin;
1	admin	logentry
2	auth	permission
3	auth	group
4	contenttypes	contenttype
5	sessions	session
6	core	usuario
7	cuentas	plancuenta
8	comprobantes	comprobante
9	comprobantes	comprobantelinea
10	core	informacionempresa
11	cartera	cliente
12	cartera	proveedor
13	cartera	cuentacartera
14	cartera	movimientocartera
15	operaciones	compra
16	operaciones	loteinventario
17	operaciones	producto
18	operaciones	movimientoinventario
19	operaciones	detallecompra
20	operaciones	venta
21	operaciones	detalleventa
\.


--
-- Data for Name: django_migrations; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_migrations (id, app, name, applied) FROM stdin;
1	contenttypes	0001_initial	2026-12-04 00:40:53.688721+00
2	contenttypes	0002_remove_content_type_name	2026-12-04 00:40:53.709865+00
3	auth	0001_initial	2026-12-04 00:40:53.767499+00
4	auth	0002_alter_permission_name_max_length	2026-12-04 00:40:53.784172+00
5	auth	0003_alter_user_email_max_length	2026-12-04 00:40:53.801009+00
6	auth	0004_alter_user_username_opts	2026-12-04 00:40:53.818825+00
7	auth	0005_alter_user_last_login_null	2026-12-04 00:40:53.833328+00
8	auth	0006_require_contenttypes_0002	2026-12-04 00:40:53.842738+00
9	auth	0007_alter_validators_add_error_messages	2026-12-04 00:40:53.862396+00
10	auth	0008_alter_user_username_max_length	2026-12-04 00:40:53.87505+00
11	auth	0009_alter_user_last_name_max_length	2026-12-04 00:40:53.892108+00
12	auth	0010_alter_group_name_max_length	2026-12-04 00:40:53.909994+00
13	auth	0011_update_proxy_permissions	2026-12-04 00:40:53.925854+00
14	auth	0012_alter_user_first_name_max_length	2026-12-04 00:40:53.941672+00
15	core	0001_initial	2026-12-04 00:40:54.002021+00
16	admin	0001_initial	2026-12-04 00:40:54.044029+00
17	admin	0002_logentry_remove_auto_add	2026-12-04 00:40:54.062649+00
18	admin	0003_logentry_add_action_flag_choices	2026-12-04 00:40:54.079244+00
19	sessions	0001_initial	2026-12-04 00:40:54.102335+00
20	cuentas	0001_initial	2026-12-13 19:31:54.628813+00
21	cuentas	0002_seed_plan_cuentas	2026-12-13 19:31:55.08909+00
22	comprobantes	0001_initial	2026-12-13 19:31:55.331567+00
23	core	0002_informacionempresa	2026-12-14 23:45:02.711098+00
24	cartera	0001_initial	2026-12-15 23:59:04.210024+00
25	cartera	0002_cliente_activo_cliente_ci_cliente_ciudad_and_more	2026-12-15 23:59:04.385414+00
26	comprobantes	0002_comprobante_cliente_comprobante_proveedor_and_more	2026-12-15 23:59:04.485859+00
27	cartera	0003_cuentacartera_movimientocartera_and_more	2026-12-18 23:46:15.300158+00
28	operaciones	0001_initial	2026-12-19 00:13:13.685157+00
\.


--
-- Data for Name: informacion_empresa; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.informacion_empresa (id, creado, modificado, razon_social, nombre_comercial, tipo_sociedad, nit, actividad_economica, direccion, telefono, correo, representante_legal) FROM stdin;
1	2026-12-16 00:04:41.210865+00	2026-12-16 00:04:41.210905+00	Zentra Demo Contable S.R.L.	Zentra Contable	Sociedad de Responsabilidad Limitada	1020304050	Servicios de consultoría y gestión comercial	Av. Arce 2500, La Paz	+591 2 244-0000	contacto@zentra.local	Pedro Antonio López Chumacero
\.


--
-- Data for Name: lotes_inventario; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.lotes_inventario (id, creado, modificado, numero_lote, cantidad_inicial, cantidad_actual, costo_unitario, fecha_ingreso, fecha_caducidad, estado, compra_id, proveedor_id, producto_id) FROM stdin;
4	2026-12-19 00:13:15.127653+00	2026-12-19 00:13:15.127718+00	LOT-20261215-00001	30.00	30.00	15.66	2026-12-15	2027-06-16	activo	2	2	4
6	2026-12-19 00:13:15.156964+00	2026-12-19 00:13:15.156998+00	LOT-20261215-00003	40.00	40.00	10.44	2026-12-15	2027-06-16	activo	2	2	6
1	2026-12-19 00:13:15.005094+00	2026-12-19 00:13:15.245532+00	LOT-20261213-00001	25.00	21.00	19.14	2026-12-13	2027-06-16	activo	1	1	1
2	2026-12-19 00:13:15.024094+00	2026-12-19 00:13:15.266298+00	LOT-20261213-00002	15.00	13.00	24.36	2026-12-13	2026-12-23	activo	1	1	2
3	2026-12-19 00:13:15.039949+00	2026-12-19 00:13:15.345932+00	LOT-20261213-00003	20.00	15.00	26.10	2026-12-13	2027-06-16	activo	1	1	3
5	2026-12-19 00:13:15.142274+00	2026-12-19 00:13:15.364768+00	LOT-20261215-00002	12.00	9.00	31.32	2026-12-15	2027-06-16	activo	2	2	5
\.


--
-- Data for Name: movimientos_cartera; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.movimientos_cartera (id, creado, modificado, fecha, monto, metodo_pago, referencia, observacion, cuenta_id, registrado_por_id) FROM stdin;
1	2026-12-18 23:46:16.474451+00	2026-12-18 23:46:16.474479+00	2026-12-08	2400.00	transferencia	TRF-8801	Anticipo bancario	2	3
2	2026-12-18 23:46:16.494036+00	2026-12-18 23:46:16.494101+00	2026-12-04	1200.00	efectivo	REC-104	Pago total al contado	3	3
3	2026-12-18 23:46:16.540644+00	2026-12-18 23:46:16.540673+00	2026-12-10	2000.00	cheque	CHQ-310	Primer pago programado	6	3
\.


--
-- Data for Name: movimientos_inventario; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.movimientos_inventario (id, creado, modificado, tipo, cantidad, saldo_lote, costo_unitario, costo_total, fecha, referencia, observacion, lote_id, usuario_id, producto_id) FROM stdin;
1	2026-12-19 00:13:15.008659+00	2026-12-19 00:13:15.008715+00	entrada	25.00	25.00	19.14	478.50	2026-12-13	COMP-2026-00001	Recepción compra COMP-2026-00001 (Proveedor ficticio J-05)	1	3	1
2	2026-12-19 00:13:15.026804+00	2026-12-19 00:13:15.026839+00	entrada	15.00	15.00	24.36	365.40	2026-12-13	COMP-2026-00001	Recepción compra COMP-2026-00001 (Proveedor ficticio J-05)	2	3	2
3	2026-12-19 00:13:15.04215+00	2026-12-19 00:13:15.042183+00	entrada	20.00	20.00	26.10	522.00	2026-12-13	COMP-2026-00001	Recepción compra COMP-2026-00001 (Proveedor ficticio J-05)	3	3	3
4	2026-12-19 00:13:15.130035+00	2026-12-19 00:13:15.130069+00	entrada	30.00	30.00	15.66	469.80	2026-12-15	COMP-2026-00002	Recepción compra COMP-2026-00002 (Alimentos Andinos S.A.)	4	3	4
5	2026-12-19 00:13:15.144561+00	2026-12-19 00:13:15.144595+00	entrada	12.00	12.00	31.32	375.84	2026-12-15	COMP-2026-00002	Recepción compra COMP-2026-00002 (Alimentos Andinos S.A.)	5	3	5
6	2026-12-19 00:13:15.159209+00	2026-12-19 00:13:15.159241+00	entrada	40.00	40.00	10.44	417.60	2026-12-15	COMP-2026-00002	Recepción compra COMP-2026-00002 (Alimentos Andinos S.A.)	6	3	6
7	2026-12-19 00:13:15.251129+00	2026-12-19 00:13:15.251164+00	salida	4.00	21.00	19.14	76.56	2026-12-16	VTA-2026-00001	Venta POS VTA-2026-00001	1	3	1
8	2026-12-19 00:13:15.270959+00	2026-12-19 00:13:15.270988+00	salida	2.00	13.00	24.36	48.72	2026-12-16	VTA-2026-00001	Venta POS VTA-2026-00001	2	3	2
9	2026-12-19 00:13:15.350347+00	2026-12-19 00:13:15.350373+00	salida	5.00	15.00	26.10	130.50	2026-12-17	VTA-2026-00002	Venta POS VTA-2026-00002	3	3	3
10	2026-12-19 00:13:15.369508+00	2026-12-19 00:13:15.369538+00	salida	3.00	9.00	31.32	93.96	2026-12-17	VTA-2026-00002	Venta POS VTA-2026-00002	5	3	5
\.


--
-- Data for Name: plan_cuentas; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.plan_cuentas (id, creado, modificado, codigo, nombre, tipo_cuenta, subtipo, nivel, acepta_movimientos, activa, naturaleza, cuenta_padre_id) FROM stdin;
1	2026-12-13 19:31:54.643085+00	2026-12-13 19:31:54.64312+00	1	ACTIVO	activo	raiz	1	f	t	deudora	\N
2	2026-12-13 19:31:54.650341+00	2026-12-13 19:31:54.650416+00	1.1	ACTIVO CORRIENTE	activo	grupo	2	f	t	deudora	1
3	2026-12-13 19:31:54.6582+00	2026-12-13 19:31:54.65825+00	1.1.1	ACTIVO DISPONIBLE	activo	subgrupo	3	f	t	deudora	2
4	2026-12-13 19:31:54.665914+00	2026-12-13 19:31:54.665963+00	1.1.1.01	CAJA MONEDA NACIONAL	activo	detalle	4	t	t	deudora	3
5	2026-12-13 19:31:54.674004+00	2026-12-13 19:31:54.674053+00	1.1.1.02	FONDO FIJO DE CAJA CHICA	activo	detalle	4	t	t	deudora	3
6	2026-12-13 19:31:54.681605+00	2026-12-13 19:31:54.681649+00	1.1.1.04	BANCO MONEDA NACIONAL	activo	detalle	4	t	t	deudora	3
7	2026-12-13 19:31:54.688151+00	2026-12-13 19:31:54.688193+00	1.1.2	ACTIVO EXIGIBLE	activo	subgrupo	3	f	t	deudora	2
8	2026-12-13 19:31:54.695128+00	2026-12-13 19:31:54.69517+00	1.1.2.01	CUENTAS POR COBRAR	activo	detalle	4	t	t	deudora	7
9	2026-12-13 19:31:54.702584+00	2026-12-13 19:31:54.702625+00	1.1.2.02	DOCUMENTOS POR COBRAR	activo	detalle	4	t	t	deudora	7
10	2026-12-13 19:31:54.70863+00	2026-12-13 19:31:54.70867+00	1.1.2.06	CREDITO FISCAL IVA	activo	detalle	4	t	t	deudora	7
11	2026-12-13 19:31:54.714153+00	2026-12-13 19:31:54.714188+00	1.1.2.09	IUE POR COMPENSAR	activo	detalle	4	t	t	deudora	7
12	2026-12-13 19:31:54.72041+00	2026-12-13 19:31:54.720444+00	1.1.3	ACTIVO REALIZABLE	activo	subgrupo	3	f	t	deudora	2
13	2026-12-13 19:31:54.727972+00	2026-12-13 19:31:54.728011+00	1.1.3.01	INVENTARIO INICIAL	activo	detalle	4	t	t	deudora	12
14	2026-12-13 19:31:54.734179+00	2026-12-13 19:31:54.734213+00	1.1.3.02	COMPRAS	activo	detalle	4	t	t	deudora	12
15	2026-12-13 19:31:54.740201+00	2026-12-13 19:31:54.740236+00	1.1.3.03	MERCADERIAS EN TRANSITO	activo	detalle	4	t	t	deudora	12
16	2026-12-13 19:31:54.746333+00	2026-12-13 19:31:54.746409+00	1.1.3.04	INVENTARIO PRODUCTOS ORGANICOS	activo	detalle	4	t	t	deudora	12
17	2026-12-13 19:31:54.752621+00	2026-12-13 19:31:54.752791+00	1.2	ACTIVO NO CORRIENTE	activo	grupo	2	f	t	deudora	1
18	2026-12-13 19:31:54.75887+00	2026-12-13 19:31:54.758902+00	1.2.1	BIENES DE USO	activo	subgrupo	3	f	t	deudora	17
19	2026-12-13 19:31:54.764862+00	2026-12-13 19:31:54.764898+00	1.2.1.03	MUEBLES Y ENSERES	activo	detalle	4	t	t	deudora	18
20	2026-12-13 19:31:54.771045+00	2026-12-13 19:31:54.771091+00	1.2.1.04	VEHICULOS	activo	detalle	4	t	t	deudora	18
21	2026-12-13 19:31:54.777291+00	2026-12-13 19:31:54.777323+00	1.2.1.05	EQUIPO DE COMPUTACION	activo	detalle	4	t	t	deudora	18
22	2026-12-13 19:31:54.783406+00	2026-12-13 19:31:54.783438+00	1.2.1.06	EQUIPO DE REFRIGERACION	activo	detalle	4	t	t	deudora	18
23	2026-12-13 19:31:54.789381+00	2026-12-13 19:31:54.789413+00	2	PASIVO	pasivo	raiz	1	f	t	acreedora	\N
24	2026-12-13 19:31:54.795484+00	2026-12-13 19:31:54.795518+00	2.1	PASIVO CORRIENTE	pasivo	grupo	2	f	t	acreedora	23
25	2026-12-13 19:31:54.801635+00	2026-12-13 19:31:54.801671+00	2.1.1	CUENTAS POR PAGAR	pasivo	detalle	3	t	t	acreedora	24
26	2026-12-13 19:31:54.807828+00	2026-12-13 19:31:54.807861+00	2.1.3	DOCUMENTOS POR PAGAR	pasivo	detalle	3	t	t	acreedora	24
27	2026-12-13 19:31:54.813805+00	2026-12-13 19:31:54.813842+00	2.1.5	OBLIGACIONES CON EL PERSONAL	pasivo	subgrupo	3	f	t	acreedora	24
28	2026-12-13 19:31:54.819841+00	2026-12-13 19:31:54.819919+00	2.1.5.01	SUELDOS Y SALARIOS POR PAGAR	pasivo	detalle	4	t	t	acreedora	27
29	2026-12-13 19:31:54.825821+00	2026-12-13 19:31:54.825856+00	2.1.5.02	AGUINALDOS POR PAGAR	pasivo	detalle	4	t	t	acreedora	27
30	2026-12-13 19:31:54.831869+00	2026-12-13 19:31:54.831904+00	2.1.6	APORTES Y RETENCIONES POR PAGAR	pasivo	subgrupo	3	f	t	acreedora	24
31	2026-12-13 19:31:54.837927+00	2026-12-13 19:31:54.837962+00	2.1.6.01	CAJA NACIONAL DE SALUD	pasivo	detalle	4	t	t	acreedora	30
32	2026-12-13 19:31:54.843857+00	2026-12-13 19:31:54.843891+00	2.1.6.04	AFP	pasivo	detalle	4	t	t	acreedora	30
33	2026-12-13 19:31:54.849823+00	2026-12-13 19:31:54.849858+00	2.1.7	IMPUESTOS POR PAGAR	pasivo	subgrupo	3	f	t	acreedora	24
34	2026-12-13 19:31:54.85581+00	2026-12-13 19:31:54.855846+00	2.1.7.01	RC IVA DEPENDIENTES	pasivo	detalle	4	t	t	acreedora	33
35	2026-12-13 19:31:54.861821+00	2026-12-13 19:31:54.861857+00	2.1.7.04	IT POR PAGAR	pasivo	detalle	4	t	t	acreedora	33
36	2026-12-13 19:31:54.867822+00	2026-12-13 19:31:54.867857+00	2.1.7.05	IUE POR PAGAR	pasivo	detalle	4	t	t	acreedora	33
37	2026-12-13 19:31:54.874595+00	2026-12-13 19:31:54.874638+00	2.1.7.06	IT ACUMULADO POR PAGAR	pasivo	detalle	4	t	t	acreedora	33
38	2026-12-13 19:31:54.882166+00	2026-12-13 19:31:54.882201+00	2.1.8	DEBITO FISCAL IVA	pasivo	detalle	3	t	t	acreedora	24
39	2026-12-13 19:31:54.888604+00	2026-12-13 19:31:54.888677+00	2.5	DEPRECIACION ACUMULADA	pasivo	grupo	2	f	t	acreedora	23
40	2026-12-13 19:31:54.895233+00	2026-12-13 19:31:54.895277+00	2.5.2	DEPRECIACION ACUMULADA MUEBLES Y ENSERES	pasivo	detalle	3	t	t	acreedora	39
41	2026-12-13 19:31:54.900574+00	2026-12-13 19:31:54.900603+00	2.5.4	DEPRECIACION ACUMULADA EQUIPO DE COMPUTACION	pasivo	detalle	3	t	t	acreedora	39
42	2026-12-13 19:31:54.905764+00	2026-12-13 19:31:54.905795+00	3	PATRIMONIO	patrimonio	raiz	1	f	t	acreedora	\N
43	2026-12-13 19:31:54.910515+00	2026-12-13 19:31:54.910545+00	3.1	CAPITAL SOCIAL	patrimonio	detalle	2	t	t	acreedora	42
44	2026-12-13 19:31:54.915588+00	2026-12-13 19:31:54.915617+00	3.3	UTILIDADES RETENIDAS	patrimonio	detalle	2	t	t	acreedora	42
45	2026-12-13 19:31:54.92049+00	2026-12-13 19:31:54.920519+00	3.4	PERDIDAS ACUMULADAS	patrimonio	detalle	2	t	t	deudora	42
46	2026-12-13 19:31:54.925601+00	2026-12-13 19:31:54.925631+00	3.5	UTILIDAD DE LA GESTION	patrimonio	detalle	2	t	t	acreedora	42
47	2026-12-13 19:31:54.930559+00	2026-12-13 19:31:54.930588+00	3.6	PERDIDA DE LA GESTION	patrimonio	detalle	2	t	t	deudora	42
48	2026-12-13 19:31:54.934778+00	2026-12-13 19:31:54.934806+00	5	CUENTAS DE INGRESOS	ingreso	raiz	1	f	t	acreedora	\N
49	2026-12-13 19:31:54.939358+00	2026-12-13 19:31:54.939386+00	5.1	INGRESOS	ingreso	grupo	2	f	t	acreedora	48
50	2026-12-13 19:31:54.944486+00	2026-12-13 19:31:54.944515+00	5.1.1	INGRESOS DE OPERACION	ingreso	subgrupo	3	f	t	acreedora	49
51	2026-12-13 19:31:54.949457+00	2026-12-13 19:31:54.949485+00	5.1.1.01	VENTAS	ingreso	detalle	4	t	t	acreedora	50
52	2026-12-13 19:31:54.953897+00	2026-12-13 19:31:54.953927+00	5.1.2	OTROS INGRESOS	ingreso	subgrupo	3	f	t	acreedora	49
53	2026-12-13 19:31:54.959295+00	2026-12-13 19:31:54.959325+00	5.1.2.01	DESCUENTOS SOBRE COMPRAS	ingreso	detalle	4	t	t	acreedora	52
54	2026-12-13 19:31:54.964561+00	2026-12-13 19:31:54.964591+00	5.1.2.02	DEVOLUCION Y BONIFICACION SOBRE COMPRAS	ingreso	detalle	4	t	t	acreedora	52
55	2026-12-13 19:31:54.969712+00	2026-12-13 19:31:54.969743+00	6	EGRESOS	gasto	raiz	1	f	t	deudora	\N
56	2026-12-13 19:31:54.974513+00	2026-12-13 19:31:54.974543+00	6.1	COSTO MERCADERIAS VENDIDAS	gasto	detalle	2	t	t	deudora	55
57	2026-12-13 19:31:54.979329+00	2026-12-13 19:31:54.979357+00	6.2	DEVOLUCION Y BONIFICACION SOBRE VENTAS	gasto	detalle	2	t	t	deudora	55
58	2026-12-13 19:31:54.984367+00	2026-12-13 19:31:54.984397+00	6.3	DESCUENTOS SOBRE VENTAS	gasto	detalle	2	t	t	deudora	55
59	2026-12-13 19:31:54.989457+00	2026-12-13 19:31:54.989487+00	6.4	GASTOS DE OPERACION	gasto	grupo	2	f	t	deudora	55
60	2026-12-13 19:31:54.994436+00	2026-12-13 19:31:54.994466+00	6.4.1	GASTOS ADMINISTRATIVOS Y DE VENTAS	gasto	subgrupo	3	f	t	deudora	59
61	2026-12-13 19:31:54.999434+00	2026-12-13 19:31:54.999463+00	6.4.1.01	ASEO Y LIMPIEZA	gasto	detalle	4	t	t	deudora	60
62	2026-12-13 19:31:55.004769+00	2026-12-13 19:31:55.004799+00	6.4.1.02	COMISIONES A VENDEDORES	gasto	detalle	4	t	t	deudora	60
63	2026-12-13 19:31:55.010192+00	2026-12-13 19:31:55.010223+00	6.4.1.04	FLETES Y TRANSPORTE	gasto	detalle	4	t	t	deudora	60
64	2026-12-13 19:31:55.015509+00	2026-12-13 19:31:55.015552+00	6.4.1.05	GASTOS DE EMPAQUE	gasto	detalle	4	t	t	deudora	60
65	2026-12-13 19:31:55.021062+00	2026-12-13 19:31:55.021091+00	6.4.1.06	MATERIAL DE ESCRITORIO	gasto	detalle	4	t	t	deudora	60
66	2026-12-13 19:31:55.026528+00	2026-12-13 19:31:55.026562+00	6.4.1.07	COMBUSTIBLES Y LUBRICANTES	gasto	detalle	4	t	t	deudora	60
67	2026-12-13 19:31:55.032229+00	2026-12-13 19:31:55.032262+00	6.4.1.08	ALQUILERES	gasto	detalle	4	t	t	deudora	60
68	2026-12-13 19:31:55.037631+00	2026-12-13 19:31:55.037664+00	6.4.1.09	SERVICIOS BASICOS	gasto	detalle	4	t	t	deudora	60
69	2026-12-13 19:31:55.043656+00	2026-12-13 19:31:55.043715+00	6.4.1.10	PUBLICIDAD Y MARKETING	gasto	detalle	4	t	t	deudora	60
70	2026-12-13 19:31:55.049179+00	2026-12-13 19:31:55.049213+00	6.4.1.11	MANTENIMIENTO Y REPARACIONES	gasto	detalle	4	t	t	deudora	60
71	2026-12-13 19:31:55.054511+00	2026-12-13 19:31:55.054543+00	6.4.2	IMPUESTOS FISCALES E INDIRECTOS	gasto	subgrupo	3	f	t	deudora	59
72	2026-12-13 19:31:55.060068+00	2026-12-13 19:31:55.060097+00	6.4.2.01	GASTO IT	gasto	detalle	4	t	t	deudora	71
73	2026-12-13 19:31:55.065717+00	2026-12-13 19:31:55.065748+00	6.4.2.02	SUELDOS Y SALARIOS	gasto	detalle	4	t	t	deudora	71
74	2026-12-13 19:31:55.071077+00	2026-12-13 19:31:55.071106+00	6.4.2.03	APORTES PATRONALES	gasto	detalle	4	t	t	deudora	71
75	2026-12-13 19:31:55.076346+00	2026-12-13 19:31:55.076377+00	6.5	GASTOS NO OPERACIONALES	gasto	grupo	2	f	t	deudora	55
76	2026-12-13 19:31:55.081524+00	2026-12-13 19:31:55.081554+00	6.5.1	PERDIDA POR MERMA	gasto	detalle	3	t	t	deudora	75
77	2026-12-13 19:31:55.086661+00	2026-12-13 19:31:55.086718+00	6.5.2	PERDIDA POR CADUCIDAD	gasto	detalle	3	t	t	deudora	75
\.


--
-- Data for Name: productos; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.productos (id, creado, modificado, codigo, nombre, descripcion, categoria, unidad_medida, precio_compra, precio_venta, stock_minimo, perecedero, activo, cuenta_costo_venta_id, cuenta_ingreso_id, cuenta_inventario_id) FROM stdin;
1	2026-12-19 00:13:14.892856+00	2026-12-19 00:13:15.012973+00	ORG-001	Quinua Real Orgánica 1kg		Granos	bolsa	22.00	35.00	10.00	t	t	\N	\N	\N
2	2026-12-19 00:13:14.902324+00	2026-12-19 00:13:15.029782+00	ORG-002	Miel de Abeja Pura 500g		Endulzantes	frasco	28.00	45.00	8.00	t	t	\N	\N	\N
3	2026-12-19 00:13:14.909544+00	2026-12-19 00:13:15.044789+00	ORG-003	Café Orgánico Yungas 250g		Bebidas	bolsa	30.00	48.00	6.00	t	t	\N	\N	\N
4	2026-12-19 00:13:14.918198+00	2026-12-19 00:13:15.132739+00	ORG-004	Chía Orgánica 500g		Semillas	bolsa	18.00	30.00	10.00	t	t	\N	\N	\N
5	2026-12-19 00:13:14.923574+00	2026-12-19 00:13:15.147267+00	ORG-005	Aceite de Coco Virgen 300ml		Aceites	frasco	36.00	58.00	5.00	t	t	\N	\N	\N
6	2026-12-19 00:13:14.928933+00	2026-12-19 00:13:15.161868+00	ORG-006	Amaranto Pop Orgánico 250g		Cereales	bolsa	12.00	20.00	10.00	t	t	\N	\N	\N
\.


--
-- Data for Name: proveedores; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.proveedores (id, creado, modificado, codigo, nombre, activo, ci, ciudad, direccion, email, nit, pais, telefono) FROM stdin;
1	2026-12-16 00:04:37.733662+00	2026-12-16 00:04:37.733761+00	J05-PROV-001	Proveedor ficticio J-05	t	\N	La Paz		\N	\N	Bolivia	\N
2	2026-12-18 23:46:16.439749+00	2026-12-18 23:46:16.439787+00	PROV-002	Alimentos Andinos S.A.	t	\N	Cochabamba		ventas@andinos.example	1029384701	Bolivia	44223344
\.


--
-- Data for Name: ventas; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.ventas (id, creado, modificado, numero, correlativo, gestion, fecha, fecha_vencimiento, con_factura, condicion_pago, metodo_pago, subtotal_neto, debito_fiscal_iva, impuesto_it, total, costo_total_peps, estado, observaciones, motivo_anulacion, anulado_por_id, cliente_id, comprobante_id, creado_por_id, cuenta_cartera_id) FROM stdin;
1	2026-12-19 00:13:15.23654+00	2026-12-19 00:13:15.324898+00	VTA-2026-00001	1	2026	2026-12-16	\N	t	contado	efectivo	200.10	29.90	6.90	230.00	125.28	completada	Venta POS mostrador al contado (seed)		\N	\N	28	3	\N
2	2026-12-19 00:13:15.339887+00	2026-12-19 00:13:15.432882+00	VTA-2026-00002	2	2026	2026-12-17	2027-01-17	t	credito	transferencia	360.18	53.82	12.42	414.00	224.46	completada	Venta POS mayorista a crédito (seed)		\N	1	29	3	8
\.


--
-- Name: auth_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_group_id_seq', 1, false);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_group_permissions_id_seq', 1, false);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_permission_id_seq', 84, true);


--
-- Name: clientes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.clientes_id_seq', 3, true);


--
-- Name: compras_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.compras_id_seq', 2, true);


--
-- Name: comprobante_lineas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.comprobante_lineas_id_seq', 70, true);


--
-- Name: comprobantes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.comprobantes_id_seq', 29, true);


--
-- Name: core_usuario_groups_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.core_usuario_groups_id_seq', 1, false);


--
-- Name: core_usuario_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.core_usuario_id_seq', 3, true);


--
-- Name: core_usuario_user_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.core_usuario_user_permissions_id_seq', 1, false);


--
-- Name: cuentas_cartera_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.cuentas_cartera_id_seq', 8, true);


--
-- Name: detalle_compras_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.detalle_compras_id_seq', 6, true);


--
-- Name: detalle_ventas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.detalle_ventas_id_seq', 4, true);


--
-- Name: django_admin_log_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_admin_log_id_seq', 1, false);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_content_type_id_seq', 21, true);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_migrations_id_seq', 28, true);


--
-- Name: informacion_empresa_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.informacion_empresa_id_seq', 1, false);


--
-- Name: lotes_inventario_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.lotes_inventario_id_seq', 6, true);


--
-- Name: movimientos_cartera_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.movimientos_cartera_id_seq', 3, true);


--
-- Name: movimientos_inventario_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.movimientos_inventario_id_seq', 10, true);


--
-- Name: plan_cuentas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.plan_cuentas_id_seq', 77, true);


--
-- Name: productos_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.productos_id_seq', 6, true);


--
-- Name: proveedores_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.proveedores_id_seq', 2, true);


--
-- Name: ventas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.ventas_id_seq', 2, true);


--
-- Name: auth_group auth_group_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_name_key UNIQUE (name);


--
-- Name: auth_group_permissions auth_group_permissions_group_id_permission_id_0cd325b0_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_permission_id_0cd325b0_uniq UNIQUE (group_id, permission_id);


--
-- Name: auth_group_permissions auth_group_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_pkey PRIMARY KEY (id);


--
-- Name: auth_permission auth_permission_content_type_id_codename_01ab375a_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_codename_01ab375a_uniq UNIQUE (content_type_id, codename);


--
-- Name: auth_permission auth_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_pkey PRIMARY KEY (id);


--
-- Name: clientes clientes_ci_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_ci_key UNIQUE (ci);


--
-- Name: clientes clientes_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_codigo_key UNIQUE (codigo);


--
-- Name: clientes clientes_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_email_key UNIQUE (email);


--
-- Name: clientes clientes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_pkey PRIMARY KEY (id);


--
-- Name: clientes clientes_telefono_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.clientes
    ADD CONSTRAINT clientes_telefono_key UNIQUE (telefono);


--
-- Name: compras compra_secuencia_unica; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compra_secuencia_unica UNIQUE (gestion, correlativo);


--
-- Name: compras compras_numero_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_numero_key UNIQUE (numero);


--
-- Name: compras compras_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_pkey PRIMARY KEY (id);


--
-- Name: comprobante_lineas comprobante_lineas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobante_lineas
    ADD CONSTRAINT comprobante_lineas_pkey PRIMARY KEY (id);


--
-- Name: comprobantes comprobante_secuencia_unica; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobante_secuencia_unica UNIQUE (tipo, gestion, correlativo);


--
-- Name: comprobantes comprobantes_numero_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_numero_key UNIQUE (numero);


--
-- Name: comprobantes comprobantes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_pkey PRIMARY KEY (id);


--
-- Name: core_usuario_groups core_usuario_groups_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_groups
    ADD CONSTRAINT core_usuario_groups_pkey PRIMARY KEY (id);


--
-- Name: core_usuario_groups core_usuario_groups_usuario_id_group_id_bde3c750_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_groups
    ADD CONSTRAINT core_usuario_groups_usuario_id_group_id_bde3c750_uniq UNIQUE (usuario_id, group_id);


--
-- Name: core_usuario core_usuario_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario
    ADD CONSTRAINT core_usuario_pkey PRIMARY KEY (id);


--
-- Name: core_usuario_user_permissions core_usuario_user_permis_usuario_id_permission_id_7a048d24_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_user_permissions
    ADD CONSTRAINT core_usuario_user_permis_usuario_id_permission_id_7a048d24_uniq UNIQUE (usuario_id, permission_id);


--
-- Name: core_usuario_user_permissions core_usuario_user_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_user_permissions
    ADD CONSTRAINT core_usuario_user_permissions_pkey PRIMARY KEY (id);


--
-- Name: core_usuario core_usuario_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario
    ADD CONSTRAINT core_usuario_username_key UNIQUE (username);


--
-- Name: cuentas_cartera cuentas_cartera_numero_documento_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cuentas_cartera
    ADD CONSTRAINT cuentas_cartera_numero_documento_key UNIQUE (numero_documento);


--
-- Name: cuentas_cartera cuentas_cartera_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cuentas_cartera
    ADD CONSTRAINT cuentas_cartera_pkey PRIMARY KEY (id);


--
-- Name: detalle_compras detalle_compras_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_compras
    ADD CONSTRAINT detalle_compras_pkey PRIMARY KEY (id);


--
-- Name: detalle_ventas detalle_ventas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_ventas
    ADD CONSTRAINT detalle_ventas_pkey PRIMARY KEY (id);


--
-- Name: django_admin_log django_admin_log_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_pkey PRIMARY KEY (id);


--
-- Name: django_content_type django_content_type_app_label_model_76bd3d3b_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_app_label_model_76bd3d3b_uniq UNIQUE (app_label, model);


--
-- Name: django_content_type django_content_type_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_pkey PRIMARY KEY (id);


--
-- Name: django_migrations django_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_migrations
    ADD CONSTRAINT django_migrations_pkey PRIMARY KEY (id);


--
-- Name: django_session django_session_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_session
    ADD CONSTRAINT django_session_pkey PRIMARY KEY (session_key);


--
-- Name: informacion_empresa informacion_empresa_nit_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.informacion_empresa
    ADD CONSTRAINT informacion_empresa_nit_key UNIQUE (nit);


--
-- Name: informacion_empresa informacion_empresa_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.informacion_empresa
    ADD CONSTRAINT informacion_empresa_pkey PRIMARY KEY (id);


--
-- Name: lotes_inventario lotes_inventario_numero_lote_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lotes_inventario
    ADD CONSTRAINT lotes_inventario_numero_lote_key UNIQUE (numero_lote);


--
-- Name: lotes_inventario lotes_inventario_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lotes_inventario
    ADD CONSTRAINT lotes_inventario_pkey PRIMARY KEY (id);


--
-- Name: movimientos_cartera movimientos_cartera_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_cartera
    ADD CONSTRAINT movimientos_cartera_pkey PRIMARY KEY (id);


--
-- Name: movimientos_inventario movimientos_inventario_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_pkey PRIMARY KEY (id);


--
-- Name: plan_cuentas plan_cuentas_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.plan_cuentas
    ADD CONSTRAINT plan_cuentas_codigo_key UNIQUE (codigo);


--
-- Name: plan_cuentas plan_cuentas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.plan_cuentas
    ADD CONSTRAINT plan_cuentas_pkey PRIMARY KEY (id);


--
-- Name: productos productos_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_codigo_key UNIQUE (codigo);


--
-- Name: productos productos_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_pkey PRIMARY KEY (id);


--
-- Name: proveedores proveedores_ci_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_ci_key UNIQUE (ci);


--
-- Name: proveedores proveedores_codigo_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_codigo_key UNIQUE (codigo);


--
-- Name: proveedores proveedores_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_email_key UNIQUE (email);


--
-- Name: proveedores proveedores_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.proveedores
    ADD CONSTRAINT proveedores_pkey PRIMARY KEY (id);


--
-- Name: ventas venta_secuencia_unica; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT venta_secuencia_unica UNIQUE (gestion, correlativo);


--
-- Name: ventas ventas_numero_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_numero_key UNIQUE (numero);


--
-- Name: ventas ventas_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_pkey PRIMARY KEY (id);


--
-- Name: auth_group_name_a6ea08ec_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);


--
-- Name: auth_group_permissions_group_id_b120cbf9; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);


--
-- Name: auth_group_permissions_permission_id_84c5c92e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);


--
-- Name: auth_permission_content_type_id_2f476e4b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);


--
-- Name: clientes_ci_8b79cbf5_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clientes_ci_8b79cbf5_like ON public.clientes USING btree (ci varchar_pattern_ops);


--
-- Name: clientes_codigo_2488c54d_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clientes_codigo_2488c54d_like ON public.clientes USING btree (codigo varchar_pattern_ops);


--
-- Name: clientes_email_c8fa8339_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clientes_email_c8fa8339_like ON public.clientes USING btree (email varchar_pattern_ops);


--
-- Name: clientes_telefono_ab6a1e26_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX clientes_telefono_ab6a1e26_like ON public.clientes USING btree (telefono varchar_pattern_ops);


--
-- Name: compras_anulado_por_id_74ab5718; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_anulado_por_id_74ab5718 ON public.compras USING btree (anulado_por_id);


--
-- Name: compras_comprobante_id_dcd689b6; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_comprobante_id_dcd689b6 ON public.compras USING btree (comprobante_id);


--
-- Name: compras_creado_por_id_2f0c08a8; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_creado_por_id_2f0c08a8 ON public.compras USING btree (creado_por_id);


--
-- Name: compras_cuenta_cartera_id_d888bdd4; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_cuenta_cartera_id_d888bdd4 ON public.compras USING btree (cuenta_cartera_id);


--
-- Name: compras_estado_a1cc5421; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_estado_a1cc5421 ON public.compras USING btree (estado);


--
-- Name: compras_estado_a1cc5421_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_estado_a1cc5421_like ON public.compras USING btree (estado varchar_pattern_ops);


--
-- Name: compras_fecha_9b0349b4; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_fecha_9b0349b4 ON public.compras USING btree (fecha);


--
-- Name: compras_gestion_1370ea7a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_gestion_1370ea7a ON public.compras USING btree (gestion);


--
-- Name: compras_numero_d552cf5c_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_numero_d552cf5c_like ON public.compras USING btree (numero varchar_pattern_ops);


--
-- Name: compras_proveedor_id_c6d95402; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_proveedor_id_c6d95402 ON public.compras USING btree (proveedor_id);


--
-- Name: compras_recibido_por_id_5da62d36; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX compras_recibido_por_id_5da62d36 ON public.compras USING btree (recibido_por_id);


--
-- Name: comprobante_lineas_comprobante_id_bffdd543; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobante_lineas_comprobante_id_bffdd543 ON public.comprobante_lineas USING btree (comprobante_id);


--
-- Name: comprobante_lineas_cuenta_id_9b56e6e1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobante_lineas_cuenta_id_9b56e6e1 ON public.comprobante_lineas USING btree (cuenta_id);


--
-- Name: comprobantes_anulado_por_id_ec24bd41; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_anulado_por_id_ec24bd41 ON public.comprobantes USING btree (anulado_por_id);


--
-- Name: comprobantes_cliente_id_684b20f3; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_cliente_id_684b20f3 ON public.comprobantes USING btree (cliente_id);


--
-- Name: comprobantes_confirmado_por_id_434d195a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_confirmado_por_id_434d195a ON public.comprobantes USING btree (confirmado_por_id);


--
-- Name: comprobantes_creado_por_id_6841ad49; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_creado_por_id_6841ad49 ON public.comprobantes USING btree (creado_por_id);


--
-- Name: comprobantes_estado_72233928; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_estado_72233928 ON public.comprobantes USING btree (estado);


--
-- Name: comprobantes_estado_72233928_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_estado_72233928_like ON public.comprobantes USING btree (estado varchar_pattern_ops);


--
-- Name: comprobantes_fecha_4c2baea5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_fecha_4c2baea5 ON public.comprobantes USING btree (fecha);


--
-- Name: comprobantes_gestion_e867d480; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_gestion_e867d480 ON public.comprobantes USING btree (gestion);


--
-- Name: comprobantes_numero_93457656_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_numero_93457656_like ON public.comprobantes USING btree (numero varchar_pattern_ops);


--
-- Name: comprobantes_proveedor_id_33645409; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX comprobantes_proveedor_id_33645409 ON public.comprobantes USING btree (proveedor_id);


--
-- Name: core_usuario_groups_group_id_55312a9a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX core_usuario_groups_group_id_55312a9a ON public.core_usuario_groups USING btree (group_id);


--
-- Name: core_usuario_groups_usuario_id_97385234; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX core_usuario_groups_usuario_id_97385234 ON public.core_usuario_groups USING btree (usuario_id);


--
-- Name: core_usuario_user_permissions_permission_id_7f881653; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX core_usuario_user_permissions_permission_id_7f881653 ON public.core_usuario_user_permissions USING btree (permission_id);


--
-- Name: core_usuario_user_permissions_usuario_id_ce4108a7; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX core_usuario_user_permissions_usuario_id_ce4108a7 ON public.core_usuario_user_permissions USING btree (usuario_id);


--
-- Name: core_usuario_username_87fc6a94_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX core_usuario_username_87fc6a94_like ON public.core_usuario USING btree (username varchar_pattern_ops);


--
-- Name: cuentas_cartera_cliente_id_80d2f0be; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_cliente_id_80d2f0be ON public.cuentas_cartera USING btree (cliente_id);


--
-- Name: cuentas_cartera_comprobante_id_1d9f536b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_comprobante_id_1d9f536b ON public.cuentas_cartera USING btree (comprobante_id);


--
-- Name: cuentas_cartera_creado_por_id_1d31fd6e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_creado_por_id_1d31fd6e ON public.cuentas_cartera USING btree (creado_por_id);


--
-- Name: cuentas_cartera_estado_2ec2b9d8; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_estado_2ec2b9d8 ON public.cuentas_cartera USING btree (estado);


--
-- Name: cuentas_cartera_estado_2ec2b9d8_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_estado_2ec2b9d8_like ON public.cuentas_cartera USING btree (estado varchar_pattern_ops);


--
-- Name: cuentas_cartera_fecha_emision_cee60b9a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_fecha_emision_cee60b9a ON public.cuentas_cartera USING btree (fecha_emision);


--
-- Name: cuentas_cartera_fecha_vencimiento_a83c38b5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_fecha_vencimiento_a83c38b5 ON public.cuentas_cartera USING btree (fecha_vencimiento);


--
-- Name: cuentas_cartera_numero_documento_f7682532_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_numero_documento_f7682532_like ON public.cuentas_cartera USING btree (numero_documento varchar_pattern_ops);


--
-- Name: cuentas_cartera_proveedor_id_0f68617e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_proveedor_id_0f68617e ON public.cuentas_cartera USING btree (proveedor_id);


--
-- Name: cuentas_cartera_tipo_e540e4a5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_tipo_e540e4a5 ON public.cuentas_cartera USING btree (tipo);


--
-- Name: cuentas_cartera_tipo_e540e4a5_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX cuentas_cartera_tipo_e540e4a5_like ON public.cuentas_cartera USING btree (tipo varchar_pattern_ops);


--
-- Name: detalle_compras_compra_id_8b19c9c6; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX detalle_compras_compra_id_8b19c9c6 ON public.detalle_compras USING btree (compra_id);


--
-- Name: detalle_compras_producto_id_56bc442c; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX detalle_compras_producto_id_56bc442c ON public.detalle_compras USING btree (producto_id);


--
-- Name: detalle_ventas_lote_id_8340f638; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX detalle_ventas_lote_id_8340f638 ON public.detalle_ventas USING btree (lote_id);


--
-- Name: detalle_ventas_producto_id_7c825a44; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX detalle_ventas_producto_id_7c825a44 ON public.detalle_ventas USING btree (producto_id);


--
-- Name: detalle_ventas_venta_id_a48402cb; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX detalle_ventas_venta_id_a48402cb ON public.detalle_ventas USING btree (venta_id);


--
-- Name: django_admin_log_content_type_id_c4bce8eb; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_admin_log_content_type_id_c4bce8eb ON public.django_admin_log USING btree (content_type_id);


--
-- Name: django_admin_log_user_id_c564eba6; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_admin_log_user_id_c564eba6 ON public.django_admin_log USING btree (user_id);


--
-- Name: django_session_expire_date_a5c62663; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);


--
-- Name: django_session_session_key_c0390e0f_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);


--
-- Name: informacion_empresa_nit_2dbdb71a_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX informacion_empresa_nit_2dbdb71a_like ON public.informacion_empresa USING btree (nit varchar_pattern_ops);


--
-- Name: lotes_inventario_compra_id_8641398b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_compra_id_8641398b ON public.lotes_inventario USING btree (compra_id);


--
-- Name: lotes_inventario_estado_01ab57b6; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_estado_01ab57b6 ON public.lotes_inventario USING btree (estado);


--
-- Name: lotes_inventario_estado_01ab57b6_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_estado_01ab57b6_like ON public.lotes_inventario USING btree (estado varchar_pattern_ops);


--
-- Name: lotes_inventario_fecha_caducidad_1207c5ca; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_fecha_caducidad_1207c5ca ON public.lotes_inventario USING btree (fecha_caducidad);


--
-- Name: lotes_inventario_fecha_ingreso_c565ec4d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_fecha_ingreso_c565ec4d ON public.lotes_inventario USING btree (fecha_ingreso);


--
-- Name: lotes_inventario_numero_lote_e73ddd51_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_numero_lote_e73ddd51_like ON public.lotes_inventario USING btree (numero_lote varchar_pattern_ops);


--
-- Name: lotes_inventario_producto_id_29dca2a4; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_producto_id_29dca2a4 ON public.lotes_inventario USING btree (producto_id);


--
-- Name: lotes_inventario_proveedor_id_358f86d1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX lotes_inventario_proveedor_id_358f86d1 ON public.lotes_inventario USING btree (proveedor_id);


--
-- Name: movimientos_cartera_cuenta_id_f78d8c24; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_cartera_cuenta_id_f78d8c24 ON public.movimientos_cartera USING btree (cuenta_id);


--
-- Name: movimientos_cartera_fecha_8544cde4; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_cartera_fecha_8544cde4 ON public.movimientos_cartera USING btree (fecha);


--
-- Name: movimientos_cartera_registrado_por_id_d628cfa1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_cartera_registrado_por_id_d628cfa1 ON public.movimientos_cartera USING btree (registrado_por_id);


--
-- Name: movimientos_inventario_fecha_0bd5a2e0; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_inventario_fecha_0bd5a2e0 ON public.movimientos_inventario USING btree (fecha);


--
-- Name: movimientos_inventario_lote_id_f8713c67; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_inventario_lote_id_f8713c67 ON public.movimientos_inventario USING btree (lote_id);


--
-- Name: movimientos_inventario_producto_id_07c8fa25; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_inventario_producto_id_07c8fa25 ON public.movimientos_inventario USING btree (producto_id);


--
-- Name: movimientos_inventario_tipo_def93c81; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_inventario_tipo_def93c81 ON public.movimientos_inventario USING btree (tipo);


--
-- Name: movimientos_inventario_tipo_def93c81_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_inventario_tipo_def93c81_like ON public.movimientos_inventario USING btree (tipo varchar_pattern_ops);


--
-- Name: movimientos_inventario_usuario_id_2032e21e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX movimientos_inventario_usuario_id_2032e21e ON public.movimientos_inventario USING btree (usuario_id);


--
-- Name: plan_cuentas_codigo_caba10c1_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX plan_cuentas_codigo_caba10c1_like ON public.plan_cuentas USING btree (codigo varchar_pattern_ops);


--
-- Name: plan_cuentas_cuenta_padre_id_361ebcf0; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX plan_cuentas_cuenta_padre_id_361ebcf0 ON public.plan_cuentas USING btree (cuenta_padre_id);


--
-- Name: productos_activo_c8089491; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_activo_c8089491 ON public.productos USING btree (activo);


--
-- Name: productos_categoria_15a4b1bf; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_categoria_15a4b1bf ON public.productos USING btree (categoria);


--
-- Name: productos_categoria_15a4b1bf_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_categoria_15a4b1bf_like ON public.productos USING btree (categoria varchar_pattern_ops);


--
-- Name: productos_codigo_5f5dbba0_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_codigo_5f5dbba0_like ON public.productos USING btree (codigo varchar_pattern_ops);


--
-- Name: productos_cuenta_costo_venta_id_fef84286; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_cuenta_costo_venta_id_fef84286 ON public.productos USING btree (cuenta_costo_venta_id);


--
-- Name: productos_cuenta_ingreso_id_ebe9919e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_cuenta_ingreso_id_ebe9919e ON public.productos USING btree (cuenta_ingreso_id);


--
-- Name: productos_cuenta_inventario_id_3237370b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX productos_cuenta_inventario_id_3237370b ON public.productos USING btree (cuenta_inventario_id);


--
-- Name: proveedores_ci_be60b886_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX proveedores_ci_be60b886_like ON public.proveedores USING btree (ci varchar_pattern_ops);


--
-- Name: proveedores_codigo_d2433e3d_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX proveedores_codigo_d2433e3d_like ON public.proveedores USING btree (codigo varchar_pattern_ops);


--
-- Name: proveedores_email_2aa930ac_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX proveedores_email_2aa930ac_like ON public.proveedores USING btree (email varchar_pattern_ops);


--
-- Name: ventas_anulado_por_id_89aaa60d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_anulado_por_id_89aaa60d ON public.ventas USING btree (anulado_por_id);


--
-- Name: ventas_cliente_id_30fc3b9d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_cliente_id_30fc3b9d ON public.ventas USING btree (cliente_id);


--
-- Name: ventas_comprobante_id_a96c6c10; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_comprobante_id_a96c6c10 ON public.ventas USING btree (comprobante_id);


--
-- Name: ventas_creado_por_id_81e36f2f; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_creado_por_id_81e36f2f ON public.ventas USING btree (creado_por_id);


--
-- Name: ventas_cuenta_cartera_id_34337c2b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_cuenta_cartera_id_34337c2b ON public.ventas USING btree (cuenta_cartera_id);


--
-- Name: ventas_estado_171a0b52; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_estado_171a0b52 ON public.ventas USING btree (estado);


--
-- Name: ventas_estado_171a0b52_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_estado_171a0b52_like ON public.ventas USING btree (estado varchar_pattern_ops);


--
-- Name: ventas_fecha_33a45caa; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_fecha_33a45caa ON public.ventas USING btree (fecha);


--
-- Name: ventas_gestion_45e2b22d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_gestion_45e2b22d ON public.ventas USING btree (gestion);


--
-- Name: ventas_numero_9159faf0_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ventas_numero_9159faf0_like ON public.ventas USING btree (numero varchar_pattern_ops);


--
-- Name: auth_group_permissions auth_group_permissio_permission_id_84c5c92e_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissions_group_id_b120cbf9_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_b120cbf9_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_permission auth_permission_content_type_id_2f476e4b_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_2f476e4b_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: compras compras_anulado_por_id_74ab5718_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_anulado_por_id_74ab5718_fk_core_usuario_id FOREIGN KEY (anulado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: compras compras_comprobante_id_dcd689b6_fk_comprobantes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_comprobante_id_dcd689b6_fk_comprobantes_id FOREIGN KEY (comprobante_id) REFERENCES public.comprobantes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: compras compras_creado_por_id_2f0c08a8_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_creado_por_id_2f0c08a8_fk_core_usuario_id FOREIGN KEY (creado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: compras compras_cuenta_cartera_id_d888bdd4_fk_cuentas_cartera_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_cuenta_cartera_id_d888bdd4_fk_cuentas_cartera_id FOREIGN KEY (cuenta_cartera_id) REFERENCES public.cuentas_cartera(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: compras compras_proveedor_id_c6d95402_fk_proveedores_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_proveedor_id_c6d95402_fk_proveedores_id FOREIGN KEY (proveedor_id) REFERENCES public.proveedores(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: compras compras_recibido_por_id_5da62d36_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.compras
    ADD CONSTRAINT compras_recibido_por_id_5da62d36_fk_core_usuario_id FOREIGN KEY (recibido_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobante_lineas comprobante_lineas_comprobante_id_bffdd543_fk_comprobantes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobante_lineas
    ADD CONSTRAINT comprobante_lineas_comprobante_id_bffdd543_fk_comprobantes_id FOREIGN KEY (comprobante_id) REFERENCES public.comprobantes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobante_lineas comprobante_lineas_cuenta_id_9b56e6e1_fk_plan_cuentas_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobante_lineas
    ADD CONSTRAINT comprobante_lineas_cuenta_id_9b56e6e1_fk_plan_cuentas_id FOREIGN KEY (cuenta_id) REFERENCES public.plan_cuentas(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobantes comprobantes_anulado_por_id_ec24bd41_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_anulado_por_id_ec24bd41_fk_core_usuario_id FOREIGN KEY (anulado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobantes comprobantes_cliente_id_684b20f3_fk_clientes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_cliente_id_684b20f3_fk_clientes_id FOREIGN KEY (cliente_id) REFERENCES public.clientes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobantes comprobantes_confirmado_por_id_434d195a_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_confirmado_por_id_434d195a_fk_core_usuario_id FOREIGN KEY (confirmado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobantes comprobantes_creado_por_id_6841ad49_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_creado_por_id_6841ad49_fk_core_usuario_id FOREIGN KEY (creado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: comprobantes comprobantes_proveedor_id_33645409_fk_proveedores_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.comprobantes
    ADD CONSTRAINT comprobantes_proveedor_id_33645409_fk_proveedores_id FOREIGN KEY (proveedor_id) REFERENCES public.proveedores(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: core_usuario_groups core_usuario_groups_group_id_55312a9a_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_groups
    ADD CONSTRAINT core_usuario_groups_group_id_55312a9a_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: core_usuario_groups core_usuario_groups_usuario_id_97385234_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_groups
    ADD CONSTRAINT core_usuario_groups_usuario_id_97385234_fk_core_usuario_id FOREIGN KEY (usuario_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: core_usuario_user_permissions core_usuario_user_pe_permission_id_7f881653_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_user_permissions
    ADD CONSTRAINT core_usuario_user_pe_permission_id_7f881653_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: core_usuario_user_permissions core_usuario_user_pe_usuario_id_ce4108a7_fk_core_usua; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.core_usuario_user_permissions
    ADD CONSTRAINT core_usuario_user_pe_usuario_id_ce4108a7_fk_core_usua FOREIGN KEY (usuario_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: cuentas_cartera cuentas_cartera_cliente_id_80d2f0be_fk_clientes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cuentas_cartera
    ADD CONSTRAINT cuentas_cartera_cliente_id_80d2f0be_fk_clientes_id FOREIGN KEY (cliente_id) REFERENCES public.clientes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: cuentas_cartera cuentas_cartera_comprobante_id_1d9f536b_fk_comprobantes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cuentas_cartera
    ADD CONSTRAINT cuentas_cartera_comprobante_id_1d9f536b_fk_comprobantes_id FOREIGN KEY (comprobante_id) REFERENCES public.comprobantes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: cuentas_cartera cuentas_cartera_creado_por_id_1d31fd6e_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cuentas_cartera
    ADD CONSTRAINT cuentas_cartera_creado_por_id_1d31fd6e_fk_core_usuario_id FOREIGN KEY (creado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: cuentas_cartera cuentas_cartera_proveedor_id_0f68617e_fk_proveedores_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.cuentas_cartera
    ADD CONSTRAINT cuentas_cartera_proveedor_id_0f68617e_fk_proveedores_id FOREIGN KEY (proveedor_id) REFERENCES public.proveedores(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: detalle_compras detalle_compras_compra_id_8b19c9c6_fk_compras_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_compras
    ADD CONSTRAINT detalle_compras_compra_id_8b19c9c6_fk_compras_id FOREIGN KEY (compra_id) REFERENCES public.compras(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: detalle_compras detalle_compras_producto_id_56bc442c_fk_productos_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_compras
    ADD CONSTRAINT detalle_compras_producto_id_56bc442c_fk_productos_id FOREIGN KEY (producto_id) REFERENCES public.productos(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: detalle_ventas detalle_ventas_lote_id_8340f638_fk_lotes_inventario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_ventas
    ADD CONSTRAINT detalle_ventas_lote_id_8340f638_fk_lotes_inventario_id FOREIGN KEY (lote_id) REFERENCES public.lotes_inventario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: detalle_ventas detalle_ventas_producto_id_7c825a44_fk_productos_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_ventas
    ADD CONSTRAINT detalle_ventas_producto_id_7c825a44_fk_productos_id FOREIGN KEY (producto_id) REFERENCES public.productos(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: detalle_ventas detalle_ventas_venta_id_a48402cb_fk_ventas_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.detalle_ventas
    ADD CONSTRAINT detalle_ventas_venta_id_a48402cb_fk_ventas_id FOREIGN KEY (venta_id) REFERENCES public.ventas(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_admin_log django_admin_log_content_type_id_c4bce8eb_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_content_type_id_c4bce8eb_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: django_admin_log django_admin_log_user_id_c564eba6_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_admin_log
    ADD CONSTRAINT django_admin_log_user_id_c564eba6_fk_core_usuario_id FOREIGN KEY (user_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: lotes_inventario lotes_inventario_compra_id_8641398b_fk_compras_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lotes_inventario
    ADD CONSTRAINT lotes_inventario_compra_id_8641398b_fk_compras_id FOREIGN KEY (compra_id) REFERENCES public.compras(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: lotes_inventario lotes_inventario_producto_id_29dca2a4_fk_productos_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lotes_inventario
    ADD CONSTRAINT lotes_inventario_producto_id_29dca2a4_fk_productos_id FOREIGN KEY (producto_id) REFERENCES public.productos(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: lotes_inventario lotes_inventario_proveedor_id_358f86d1_fk_proveedores_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.lotes_inventario
    ADD CONSTRAINT lotes_inventario_proveedor_id_358f86d1_fk_proveedores_id FOREIGN KEY (proveedor_id) REFERENCES public.proveedores(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: movimientos_cartera movimientos_cartera_cuenta_id_f78d8c24_fk_cuentas_cartera_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_cartera
    ADD CONSTRAINT movimientos_cartera_cuenta_id_f78d8c24_fk_cuentas_cartera_id FOREIGN KEY (cuenta_id) REFERENCES public.cuentas_cartera(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: movimientos_cartera movimientos_cartera_registrado_por_id_d628cfa1_fk_core_usua; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_cartera
    ADD CONSTRAINT movimientos_cartera_registrado_por_id_d628cfa1_fk_core_usua FOREIGN KEY (registrado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: movimientos_inventario movimientos_inventario_lote_id_f8713c67_fk_lotes_inventario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_lote_id_f8713c67_fk_lotes_inventario_id FOREIGN KEY (lote_id) REFERENCES public.lotes_inventario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: movimientos_inventario movimientos_inventario_producto_id_07c8fa25_fk_productos_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_producto_id_07c8fa25_fk_productos_id FOREIGN KEY (producto_id) REFERENCES public.productos(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: movimientos_inventario movimientos_inventario_usuario_id_2032e21e_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.movimientos_inventario
    ADD CONSTRAINT movimientos_inventario_usuario_id_2032e21e_fk_core_usuario_id FOREIGN KEY (usuario_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: plan_cuentas plan_cuentas_cuenta_padre_id_361ebcf0_fk_plan_cuentas_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.plan_cuentas
    ADD CONSTRAINT plan_cuentas_cuenta_padre_id_361ebcf0_fk_plan_cuentas_id FOREIGN KEY (cuenta_padre_id) REFERENCES public.plan_cuentas(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: productos productos_cuenta_costo_venta_id_fef84286_fk_plan_cuentas_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_cuenta_costo_venta_id_fef84286_fk_plan_cuentas_id FOREIGN KEY (cuenta_costo_venta_id) REFERENCES public.plan_cuentas(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: productos productos_cuenta_ingreso_id_ebe9919e_fk_plan_cuentas_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_cuenta_ingreso_id_ebe9919e_fk_plan_cuentas_id FOREIGN KEY (cuenta_ingreso_id) REFERENCES public.plan_cuentas(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: productos productos_cuenta_inventario_id_3237370b_fk_plan_cuentas_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.productos
    ADD CONSTRAINT productos_cuenta_inventario_id_3237370b_fk_plan_cuentas_id FOREIGN KEY (cuenta_inventario_id) REFERENCES public.plan_cuentas(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ventas ventas_anulado_por_id_89aaa60d_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_anulado_por_id_89aaa60d_fk_core_usuario_id FOREIGN KEY (anulado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ventas ventas_cliente_id_30fc3b9d_fk_clientes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_cliente_id_30fc3b9d_fk_clientes_id FOREIGN KEY (cliente_id) REFERENCES public.clientes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ventas ventas_comprobante_id_a96c6c10_fk_comprobantes_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_comprobante_id_a96c6c10_fk_comprobantes_id FOREIGN KEY (comprobante_id) REFERENCES public.comprobantes(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ventas ventas_creado_por_id_81e36f2f_fk_core_usuario_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_creado_por_id_81e36f2f_fk_core_usuario_id FOREIGN KEY (creado_por_id) REFERENCES public.core_usuario(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: ventas ventas_cuenta_cartera_id_34337c2b_fk_cuentas_cartera_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ventas
    ADD CONSTRAINT ventas_cuenta_cartera_id_34337c2b_fk_cuentas_cartera_id FOREIGN KEY (cuenta_cartera_id) REFERENCES public.cuentas_cartera(id) DEFERRABLE INITIALLY DEFERRED;


--
-- PostgreSQL database dump complete
--

\unrestrict Q8VhbuZ0LfIJ6CfU0O18S2fEooUOmxc4ARtTiT0XrhAoCCePzxSYXfEmQ27ldBp

